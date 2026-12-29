"""The connect selectors, run against LinkedIn HTML saved in tests/fixtures/connecting/."""
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from linkedin_bots.connecting.adapters.selenium import invite_modal as modal_module
from tests.connecting.fakes import css_matches, profile_module, results_module


class SavedMarkupTests(unittest.TestCase):
    """The selectors, run against the LinkedIn HTML saved in tests/fixtures/connecting/.

    Every other test here uses a hand-built DOM, which proves the logic but
    not that the selectors match what LinkedIn actually ships. These cases
    close that gap. They need lxml for its XPath engine — it is not needed to
    *run* the bots, so they skip rather than fail when it is absent.
    """

    @classmethod
    def setUpClass(cls):
        try:
            from lxml import html
        except ImportError:  # pragma: no cover - depends on the environment
            raise unittest.SkipTest("lxml is not installed")
        cls.html = html
        cls.examples = Path(__file__).resolve().parents[2] / "fixtures" / "connecting"

    def load(self, name):
        return self.html.fromstring(
            self.examples.joinpath(name).read_text(encoding="utf-8"))

    def card_for(self, control):
        """What find_result_card() climbs to, in lxml terms."""
        node, card = control, None
        for _ in range(12):
            node = node.getparent()
            if node is None:
                break
            hrefs = {a.get("href", "").split("?")[0].rstrip("/")
                     for a in node.xpath(".//a[contains(@href, 'linkedin.com/in/')]")}
            hrefs.discard("")
            if len(hrefs) > 1:
                break
            if hrefs:
                card = node
        return card

    def select(self, root, css):
        """Run one of the bot's CSS selectors over lxml, with the parser the
        fakes use — lxml's own CSS support is optional."""
        return [el for el in root.iter()
                if isinstance(el.tag, str)
                and css_matches(SimpleNamespace(tag=el.tag, attrs=el.attrib), css)]

    def invite_screen(self, name):
        screens = self.select(self.load(name), modal_module.INVITE_MODAL_CSS)
        self.assertEqual(len(screens), 1, name)
        return screens[0]

    def controls_named(self, root, names):
        return [el for el in root.xpath(".//button | .//a")
                if modal_module.control_named(el.get("aria-label"), el.text_content(), names)]

    def test_the_invite_screen_is_found_in_the_dialog_and_the_old_modal(self):
        for name in ("connect-dialog.html", "note-dialog.html",
                     "connect-modal.html", "note-modal.html"):
            self.invite_screen(name)

    def test_the_first_step_offers_one_send_without_a_note_and_one_add_a_note(self):
        for name in ("connect-dialog.html", "connect-modal.html"):
            screen = self.invite_screen(name)
            self.assertEqual(len(self.controls_named(screen, modal_module.SEND_WITHOUT_NOTE)), 1, name)
            self.assertEqual(len(self.controls_named(screen, modal_module.ADD_NOTE)), 1, name)

    def test_the_dialog_add_a_note_is_a_link_not_a_button(self):
        screen = self.invite_screen("connect-dialog.html")
        [add_note] = self.controls_named(screen, modal_module.ADD_NOTE)
        self.assertEqual(add_note.tag, "a")

    def test_the_note_step_offers_one_send_and_not_cancel(self):
        """Send stays disabled until the note has text."""
        for name in ("note-dialog.html", "note-modal.html"):
            screen = self.invite_screen(name)
            [send] = self.controls_named(screen, modal_module.SEND_NOTE)
            self.assertEqual(" ".join(send.text_content().split()), "Send", name)
            self.assertIsNotNone(send.get("disabled"), name)

    def test_the_note_box_is_the_editor_in_the_dialog_and_the_textarea_in_the_modal(self):
        [editor] = self.select(self.invite_screen("note-dialog.html"), modal_module.MESSAGE_BOX_CSS)
        self.assertEqual((editor.tag, editor.get("contenteditable")), ("div", "true"))
        [textarea] = self.select(self.invite_screen("note-modal.html"), modal_module.MESSAGE_BOX_CSS)
        self.assertEqual(textarea.tag, "textarea")

    def test_the_dialog_names_the_person_in_a_strong(self):
        screen = self.invite_screen("connect-dialog.html")
        self.assertEqual([s.text_content() for s in self.select(screen, modal_module.NAME_CSS)],
                         ["Natália Oliveira"])

    def test_the_follow_only_card_offers_follow_and_nothing_else(self):
        card_html = self.load("follow-person.html")
        follows = card_html.xpath(results_module.FOLLOW_XPATH)
        self.assertEqual([f.get("aria-label") for f in follows],
                         ["Follow Silvana Ferreira Alcides"])
        self.assertEqual(card_html.xpath(results_module.CONNECT_XPATH), [],
                         "this is the card the detour exists for")

    def test_the_card_climb_lands_on_the_right_person(self):
        """The row also links the shared connections; picking one of those
        would open a stranger's profile."""
        card_html = self.load("follow-person.html")
        control = card_html.xpath(results_module.FOLLOW_XPATH)[0]
        card = self.card_for(control)
        self.assertIsNotNone(card)
        self.assertEqual(card.xpath(results_module.CARD_INVITE_XPATH), [])
        links = card.xpath(".//a[contains(@href, '/in/')]")
        self.assertEqual(
            links[0].get("href").split("?")[0],
            "https://www.linkedin.com/in/silvana-ferreira-alcides-09831623/")

    def test_a_connectable_results_page_offers_no_follow_detours(self):
        page = self.load("search-results-section-new.html")
        self.assertTrue(page.xpath(results_module.CONNECT_XPATH))
        self.assertEqual(page.xpath(results_module.FOLLOW_XPATH), [])

    def test_a_connect_rendered_as_a_button_is_found(self):
        """Some accounts get <button role="link"> where others get <a>; the
        bot used to look for <a> only and saw no one to invite there."""
        page = self.load("search-results-button-connect.html")
        connects = page.xpath(results_module.CONNECT_XPATH)
        self.assertEqual([(c.tag, c.get("aria-label")) for c in connects],
                         [("button", "Invite Patrícia Mello to connect")])

    def test_the_first_paragraph_without_a_link_is_the_headline(self):
        """The name line holds an <a href=/in/> on one account and a
        <span role="link"> inside a card-wide <a> on another; the headline
        holds neither."""
        expected = {
            "search-results.html": "Tech Recruiter na UDS Tecnologia",
            "search-results-section-new.html": "Tech Recruiter | Recrutamento e seleção",
            "search-results-button-connect.html":
                "Recursos Humanos | Coordenadora de Talent Acquisition | "
                "Tech Recruiter | Headhunter  👩🏽‍💻🔎🎯",
        }
        for name, headline in expected.items():
            card = self.load(name).xpath("//div[@role='listitem']")[0]
            plain = [p for p in card.xpath(".//p")
                     if not p.xpath(results_module.LINK_IN_PARAGRAPH_XPATH)]
            self.assertEqual(plain[0].text_content().strip(), headline, name)

    def test_the_tally_counts_a_connect_rendered_as_a_button(self):
        page = self.load("search-results-button-connect.html")
        cards = self.select(page, results_module.RESULT_CARD)
        self.assertEqual(len(cards), 2)
        connectable = [card for card in cards
                       if self.select(card, results_module.INVITE_CONTROL_CSS)]
        self.assertEqual(len(connectable), 1)

    def test_only_the_follow_only_card_needs_the_profile_detour(self):
        page = self.load("search-results-button-connect.html")
        [connect] = page.xpath(results_module.CONNECT_XPATH)
        [follow] = page.xpath(results_module.FOLLOW_XPATH)
        self.assertTrue(self.card_for(connect).xpath(results_module.CARD_INVITE_XPATH))
        self.assertEqual(self.card_for(follow).xpath(results_module.CARD_INVITE_XPATH), [])

    def test_a_connect_button_still_on_the_page_means_the_invite_did_not_register(self):
        page = self.load("search-results-button-connect.html")
        driver = SimpleNamespace(find_elements=lambda by, xpath: page.xpath(xpath))
        modal = modal_module.SeleniumInviteModal(
            driver, SimpleNamespace(check=lambda: True), pause=lambda *a: None)
        with patch.object(modal_module.time, "sleep"):
            self.assertFalse(modal.verify_successful_invitation_sent(
                "Invite Patrícia Mello to connect", "Patrícia Mello"))

    def test_the_more_menu_labels_its_connect_on_an_inner_div(self):
        """Saved from a live Follow-only profile with the menu open. The
        first cut of this feature looked for a labelled <a> or <button> and
        found nothing here, so every one of those people was skipped."""
        menu = self.load("profile-more-menu.html")

        self.assertEqual(
            menu.xpath("//a[starts-with(@aria-label, 'Invite ')] | "
                       "//button[starts-with(@aria-label, 'Invite ')]"), [],
            "the link does not carry the label")

        labelled = menu.xpath("//*[starts-with(@aria-label, 'Invite ') and "
                              "contains(@aria-label, 'to connect')]")
        self.assertEqual([e.tag for e in labelled], ["div"])
        self.assertEqual(labelled[0].get("aria-label"),
                         "Invite Alex Nájera Arcia to connect")

        clickable = labelled[0].xpath(profile_module.CLICKABLE_XPATH)
        self.assertEqual(clickable[0].tag, "a",
                         "the <a> around it is what carries the action")
        self.assertIn("/preload/custom-invite/", clickable[0].get("href"))

    def test_the_more_menu_item_reads_connect(self):
        """The last-resort match, for a menu that carries no label at all."""
        menu = self.load("profile-more-menu.html")
        items = menu.xpath("//*[@role='menu']//*[@role='menuitem']")
        texts = [" ".join(item.text_content().split()) for item in items]
        self.assertIn("Connect", texts)

    def under_a_top_bar(self, *content):
        """A whole page: a bar with a More button of its own, then ``content``."""
        page = self.html.fromstring(
            '<html><body><header><button aria-label="More"></button></header></body></html>')
        page.find("body").extend(content)
        return page

    def test_a_more_button_outside_the_profile_is_not_the_profiles(self):
        """The top bar's More opened a menu with no Connect in it."""
        page = self.under_a_top_bar(self.load("profile.html"))
        found = page.xpath(profile_module.MORE_BUTTON_XPATH)
        self.assertEqual(len(found), 2)
        for button in found:
            self.assertTrue(button.xpath("ancestor::section[@aria-label='Primary content']"))

    def test_a_top_bar_alone_does_not_pass_for_a_rendered_profile(self):
        """It renders first; taking it for the profile's gave the person up
        before their own More button was on the page."""
        self.assertEqual(self.under_a_top_bar().xpath(profile_module.MORE_BUTTON_XPATH), [])

    def test_a_more_button_known_only_by_its_text_is_found(self):
        profile = self.load("profile.html")
        buttons = profile.xpath("//button[@aria-label='More']")
        for button in buttons:
            del button.attrib["aria-label"]
            button.text = "More"
        self.assertEqual(profile.xpath(profile_module.MORE_BUTTON_XPATH), buttons)

    def test_the_profile_carries_a_more_button_and_a_named_connect(self):
        profile = self.load("profile.html")
        self.assertTrue(profile.xpath(profile_module.MORE_BUTTON_XPATH))
        # PROFILE_CONNECT_CSS as XPath — lxml's CSS support is optional.
        connects = profile.xpath(
            "//a[starts-with(@aria-label, 'Invite ') and "
            "contains(@aria-label, 'to connect')] | "
            "//button[starts-with(@aria-label, 'Invite ') and "
            "contains(@aria-label, 'to connect')]")
        self.assertEqual([c.get("aria-label") for c in connects],
                         ["Invite Renata Santos to connect"])
