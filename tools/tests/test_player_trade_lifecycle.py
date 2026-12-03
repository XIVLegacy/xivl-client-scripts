from __future__ import annotations

import hashlib
import json
import os
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retail_script import decode_lpb  # noqa: E402


REPO = Path(__file__).resolve().parents[2]
SCRIPTS = (
    Path(os.environ.get("XIVL_LUA_SCRIPTS_DIR", str(REPO / "lua" / "scripts")))
    .expanduser()
    .absolute()
)


def compact(relative: str) -> str:
    return " ".join((SCRIPTS / relative).read_text(encoding="utf-8").split())


class PlayerTradeLifecycleCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if os.environ.get("XIVL_CORPUS_ABSENT") == "1" or not SCRIPTS.is_dir():
            raise unittest.SkipTest("local retail Lua corpus is absent")

    def test_invitation_uses_trade_relation_group_and_variation(self) -> None:
        player = compact("chara/player/playerbaseclass_cliprog.lua")
        relation = compact("group/relationgroup/traderelationgroup.lua")
        confirm = compact("command/system/confirmtradecommand.lua")
        for relative in (
            "command/system/tradeoffercommand.lua",
            "command/system/tradeoffercancelcommand.lua",
        ):
            can_fire = compact(relative)
            for pattern in (
                "A1_2.isPlayer",
                "A1_2.isMyPlayer",
                "A6_2 == nil",
                "A6_2._isAlive",
                "A1_2.isLiving",
                "A6_2.isLiving",
                "A1_2.isActiveMode",
            ):
                self.assertIn(pattern, can_fire)
        self.assertIn("L3_2 = 50002 L1_2 = L1_2(L2_2, L3_2)", player)
        self.assertIn(
            'L3_2 = 200001 L4_2 = "work" L5_2 = "_globalTemp" L6_2 = "host"',
            relation,
        )
        self.assertIn(
            'L3_2 = 200002 L4_2 = "work" L5_2 = "_globalTemp" L6_2 = "variableCommand"',
            relation,
        )
        self.assertIn("A1_2.getConfirmTradeCommandVariation", confirm)
        self.assertIn("L12_2 = A2_2 == L11_2 return L12_2", confirm)
        self.assertNotIn("if A2_2 == nil", confirm)
        self.assertIn("30000 <= L1_2 and L1_2 <= 39999", confirm)
        self.assertIn("L0_1.fire = L1_1", confirm)

    def test_native_tray_callbacks_keep_the_widget_boundary(self) -> None:
        command = compact("command/system/tradeexecutecommand.lua")
        connector = compact("widget/desktopwidget_connector.lua")
        for callback in (
            "dictateOpenTradeWidget",
            "dictateCloseTradeWidget",
            "checkReplyTradeWidget",
            "dictateNoticeTradeWidget",
        ):
            self.assertIn(callback, command)
            self.assertIn(callback, connector)
        self.assertIn('L5_2 = 4 L6_2 = "TradeWidget"', connector)
        self.assertIn("A1_2._getTradingItem L7_2 = A2_2", connector)

    def test_widget_operation_result_map_is_stable(self) -> None:
        source = compact("widget/tradewidget.lua")
        expected = (
            "L2_2 = 1 L3_2 = L1_2",
            "L1_2 = 2 L2_2 = 0",
            "L2_2 = 3 L3_2 = L1_2",
            "L2_2 = 4 L3_2 = L1_2 L4_2 = 100",
            "L5_2.chosenOperation = 11",
            "L5_2.chosenOperation = 12",
            "L5_2.chosenOperation = 13",
        )
        for pattern in expected:
            self.assertIn(pattern, source)
        self.assertIn("L4_2.reservedSlot = L5_2", source)
        self.assertIn("L3_2.chosenOperation = 4", source)
        self.assertIn(
            "L2_2 = L1_2 L3_2 = nil L4_2 = nil L5_2 = nil L6_2 = nil "
            "return L2_2, L3_2, L4_2, L5_2, L6_2",
            source,
        )
        self.assertIn(
            "L2_2 = 3 L3_2 = L1_2 L4_2 = A0_2.work L4_2 = L4_2.chosenPackage "
            "L5_2 = A0_2.work L5_2 = L5_2.chosenItem L6_2 = A0_2.work "
            "L6_2 = L6_2.chosenStack return L2_2, L3_2, L4_2, L5_2, L6_2",
            source,
        )
        self.assertIn(
            "L2_2 = 4 L3_2 = L1_2 L4_2 = 100 L5_2 = A0_2.work "
            "L5_2 = L5_2.chosenItem L6_2 = A0_2.work L6_2 = L6_2.chosenStack "
            "return L2_2, L3_2, L4_2, L5_2, L6_2",
            source,
        )

    def test_canonical_decompile_loses_the_open_result_tail(self) -> None:
        # Retail forwards six values; see docs/player-trade-lifecycle.md.
        command = compact("command/system/tradeexecutecommand.lua")
        connector = compact("widget/desktopwidget_connector.lua")
        self.assertIn(
            "L3_2, L4_2, L5_2, L6_2, L7_2, L8_2 = L3_2(L4_2, L5_2)",
            command,
        )
        self.assertIn(
            "L4_2, L5_2 = L4_2(L5_2) return L3_2, L4_2, L5_2",
            connector,
        )

    def test_reply_codes_and_fixed_state_transitions_are_stable(self) -> None:
        command = compact("command/system/tradeexecutecommand.lua")
        widget = compact("widget/tradewidget.lua")
        reply_codes = {
            "set": 103,
            "back": 101,
            "fix": 112,
            "targetfix": 90,
            "reedit": 91,
            "doedit": 113,
            "noabort": 211,
            "noreedit": 213,
            "cantset": 203,
            "cantback": 201,
        }
        for reply, code in reply_codes.items():
            self.assertIn(f'A2_2 == "{reply}"', command)
            self.assertIn(f"L9_2 = {code}", command)
        self.assertIn("L5_2 = A0_2.tradeFix L7_2 = true", widget)
        self.assertIn("L5_2 = A0_2.tradeFix L7_2 = false", widget)
        self.assertIn("L5_2 = A0_2.tradeDestFix L7_2 = true", widget)
        self.assertIn("L5_2 = A0_2.tradeDestFix L7_2 = false", widget)
        self.assertIn(
            "L1_2 = L1_2.sourceFix if L1_2 == true then L1_2 = A0_2.work "
            "L1_2 = L1_2.destinationFix if L1_2 == true then L1_2 = true return L1_2",
            widget,
        )
        self.assertIn(
            "L5_2 = L5_2.sourceFix if L5_2 == true then L5_2 = A0_2.work "
            "L5_2.chosenOperation = 13",
            widget,
        )

    def test_close_and_relation_finalize_do_not_claim_server_teardown(self) -> None:
        command = compact("command/system/tradeexecutecommand.lua")
        relation = compact("group/relationgroup/traderelationgroup.lua")
        self.assertIn("L2_2.dictateCloseTradeWidget", command)
        self.assertIn("L0_1._onFinalize = L1_1", relation)
        self.assertIn(
            "L1_2 = desktopWidget L2_2 = L1_2 "
            "L1_2 = L1_2.processUpdateConfirmTradeCommandVariation "
            "L1_2(L2_2) end L0_1._onFinalize = L1_1",
            relation,
        )


class PlayerTradeRetailArityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        configured = os.environ.get("XIVL_TRADE_LPB_ROOT")
        if configured is None:
            raise unittest.SkipTest("explicit retail client/script root is absent")
        if not configured:
            raise ValueError("explicit retail client/script root is empty")
        cls.root = Path(configured).expanduser().absolute()
        cls.coverage = json.loads(
            (REPO / "manifests" / "retail_lua_coverage.json").read_text(
                encoding="utf-8"
            )
        )

    def payload(self, relative: str) -> bytes:
        matches = [
            row
            for row in self.coverage["resources"]
            if row.get("decodedScriptPath") == f"lua/scripts/{relative}"
        ]
        self.assertEqual(len(matches), 1)
        row = matches[0]
        original = (self.root / row["resourcePath"]).read_bytes()
        self.assertEqual(len(original), row["bytes"])
        self.assertEqual(hashlib.sha256(original).hexdigest().upper(), row["sha256"])
        decoded = decode_lpb(original)
        self.assertIsNotNone(decoded)
        assert decoded is not None
        self.assertEqual(len(decoded), row["wrapper"]["decodedPayloadBytes"])
        self.assertEqual(
            hashlib.sha256(decoded).hexdigest().upper(),
            row["wrapper"]["decodedPayloadSha256"],
        )
        self.assertEqual(decoded[:12], bytes.fromhex("1b4c75615100010404040800"))
        return decoded

    def assert_instruction(
        self, payload: bytes, offset: int, expected: tuple[int, int, int, int]
    ) -> None:
        word = struct.unpack_from("<I", payload, offset)[0]
        operands = (
            word & 63,
            (word >> 6) & 255,
            (word >> 23) & 511,
            (word >> 14) & 511,
        )
        self.assertEqual(operands, expected, f"instruction at {offset:#x}")

    def test_widget_returns_five_values_for_item_and_gil(self) -> None:
        payload = self.payload("widget/tradewidget.lua")
        # Child 31 PCs 49/67: RETURN R2..R6. Locators are in the trade contract.
        for offset in (0x4C81, 0x4CC9):
            self.assert_instruction(payload, offset, (30, 2, 6, 0))

    def test_connector_forwards_ready_and_all_widget_results(self) -> None:
        payload = self.payload("widget/desktopwidget_connector.lua")
        # Child 216 PCs 15-18: true, SELF getAskResult, open CALL, open RETURN.
        self.assert_instruction(payload, 0x1ABDF, (2, 3, 1, 0))
        self.assert_instruction(payload, 0x1ABE3, (11, 4, 2, 262))
        self.assert_instruction(payload, 0x1ABE7, (28, 4, 2, 0))
        self.assert_instruction(payload, 0x1ABEB, (30, 3, 0, 0))

    def test_command_receives_six_results_and_preserves_stack(self) -> None:
        payload = self.payload("command/system/tradeexecutecommand.lua")
        # Child 4 PC5 receives R3..R8; PCs 100-103 return stack/package/item.
        self.assert_instruction(payload, 0x57D, (28, 3, 3, 7))
        self.assert_instruction(payload, 0x6F9, (0, 14, 8, 0))
        self.assert_instruction(payload, 0x6FD, (0, 15, 6, 0))
        self.assert_instruction(payload, 0x701, (0, 16, 7, 0))
        self.assert_instruction(payload, 0x705, (30, 10, 8, 0))

    def test_trade_edit_preserves_the_focused_quantity(self) -> None:
        payload = self.payload("widget/tradeeditwidget.lua")
        # Child 1 registers the quantity control and child 7 sets its range.
        self.assert_instruction(payload, 0xD34, (28, 2, 4, 1))
        self.assert_instruction(payload, 0x1EAF, (28, 12, 6, 1))
        # Child 38 forwards the value and source to child 41.
        self.assert_instruction(payload, 0x697E, (0, 8, 4, 0))
        self.assert_instruction(payload, 0x6982, (0, 9, 2, 0))
        # Child 41 checks focus before writing work.num1.
        self.assert_instruction(payload, 0x6FF0, (23, 0, 3, 259))
        self.assert_instruction(payload, 0x6FFC, (9, 3, 261, 1))
        # Child 45 forwards the numeric conversion to the parent's setItem.
        self.assert_instruction(payload, 0x75C8, (28, 6, 2, 0))
        self.assert_instruction(payload, 0x75CC, (28, 2, 0, 1))

    def test_peer_item_name_reads_the_current_trade_actor(self) -> None:
        edit = self.payload("widget/tradeeditwidget.lua")
        # Child 58 calls getTradeActorName and branches on nil.
        self.assert_instruction(edit, 0x8A38, (11, 2, 2, 262))
        self.assert_instruction(edit, 0x8A40, (23, 1, 2, 263))
        connector = self.payload("widget/desktopwidget_connector.lua")
        # Child 14 selects the group and checks membership, life and identity.
        self.assert_instruction(connector, 0x7CDB, (11, 2, 1, 258))
        self.assert_instruction(connector, 0x7D1F, (23, 0, 9, 264))
        self.assert_instruction(connector, 0x7D3B, (23, 0, 10, 264))
        self.assert_instruction(connector, 0x7D43, (23, 1, 9, 1))
        self.assert_instruction(connector, 0x7E2A, (29, 2, 3, 0))

    def test_gil_editor_forwards_the_balance_and_selected_amount(self) -> None:
        widget = self.payload("widget/tradewidget.lua")
        # Child 4 moves the balance into the modal editor call.
        self.assert_instruction(widget, 0x1255, (11, 3, 2, 263))
        self.assert_instruction(widget, 0x128D, (0, 7, 3, 0))
        self.assert_instruction(widget, 0x1291, (28, 5, 3, 1))
        # Child 23 stages operation 4 and the supplied amount.
        self.assert_instruction(widget, 0x33B8, (9, 3, 267, 261))
        self.assert_instruction(widget, 0x33C0, (9, 3, 268, 1))

        edit = self.payload("widget/tradeeditwidget.lua")
        # Child 52 seeds num2 at zero and sets num2max from the balance.
        self.assert_instruction(edit, 0x82AE, (9, 3, 270, 260))
        self.assert_instruction(edit, 0x82B6, (9, 3, 271, 1))
        self.assert_instruction(edit, 0x82EA, (6, 7, 7, 271))
        self.assert_instruction(edit, 0x82F6, (28, 3, 6, 1))
        # Child 41 gates the num2 write, then child 47 forwards it.
        self.assert_instruction(edit, 0x704C, (23, 0, 3, 259))
        self.assert_instruction(edit, 0x7058, (9, 3, 266, 1))
        self.assert_instruction(edit, 0x775C, (6, 5, 5, 261))
        self.assert_instruction(edit, 0x776C, (28, 2, 4, 1))

    def test_gil_offer_scans_the_currency_package_for_the_catalog_entry(self) -> None:
        command = self.payload("command/system/tradeexecutecommand.lua")
        # Child 4 selects package 100 and forwards the matching 1-based index.
        self.assert_instruction(command, 0x621, (23, 0, 10, 268))
        self.assert_instruction(command, 0x63D, (1, 6, 0, 14))
        self.assert_instruction(command, 0x64D, (28, 11, 3, 2))
        self.assert_instruction(command, 0x671, (28, 17, 4, 2))
        self.assert_instruction(command, 0x689, (23, 0, 17, 274))
        self.assert_instruction(command, 0x691, (0, 7, 16, 0))
        self.assert_instruction(command, 0x69D, (23, 0, 9, 267))

    def test_gil_edit_back_releases_the_child_and_resets_the_parent(self) -> None:
        edit = self.payload("widget/tradeeditwidget.lua")
        # Child 34 selects mode 2 Back, then child 44 restores the parent.
        self.assert_instruction(edit, 0x634D, (23, 0, 5, 264))
        self.assert_instruction(edit, 0x6369, (29, 5, 2, 0))
        self.assert_instruction(edit, 0x743B, (28, 2, 3, 1))
        self.assert_instruction(edit, 0x745F, (28, 2, 4, 1))
        self.assert_instruction(edit, 0x7467, (9, 2, 268, 269))
        widget = self.payload("widget/tradewidget.lua")
        self.assert_instruction(widget, 0x36BC, (9, 1, 265, 266))
        self.assert_instruction(widget, 0x36C4, (9, 1, 267, 260))

    def test_readiness_uses_separate_source_and_destination_controls(self) -> None:
        widget = self.payload("widget/tradewidget.lua")
        # Children 13 and 14 send Fixed and Reedit to different TextBlocks.
        self.assert_instruction(widget, 0x1D1E, (1, 5, 0, 31))
        self.assert_instruction(widget, 0x1D26, (28, 3, 4, 1))
        self.assert_instruction(widget, 0x1D4A, (28, 3, 4, 1))
        self.assert_instruction(widget, 0x1FA4, (1, 4, 0, 5))
        self.assert_instruction(widget, 0x1FAC, (28, 2, 4, 1))
        self.assert_instruction(widget, 0x1FD8, (28, 2, 4, 1))
        # Child 15 selects the same fixed Label style and distinct direction styles.
        self.assert_instruction(widget, 0x20B8, (1, 4, 0, 5))
        self.assert_instruction(widget, 0x20C8, (1, 4, 0, 7))
        self.assert_instruction(widget, 0x210C, (1, 4, 0, 5))
        self.assert_instruction(widget, 0x211C, (1, 4, 0, 13))

    def test_zero_trade_variation_is_nil_and_tag_updates_refresh(self) -> None:
        payload = self.payload("group/relationgroup/traderelationgroup.lua")
        # Child 2 branches on zero and returns one nil without reading a member.
        self.assert_instruction(payload, 0x3E1, (23, 0, 1, 259))
        self.assert_instruction(payload, 0x3E9, (3, 1, 1, 0))
        self.assert_instruction(payload, 0x3ED, (30, 1, 2, 0))
        # Child 3 compares _init and work/confirmGroupCommand before the calls.
        self.assert_instruction(payload, 0x51E, (23, 0, 2, 258))
        self.assert_instruction(payload, 0x52E, (28, 3, 2, 1))
        self.assert_instruction(payload, 0x536, (23, 0, 1, 261))
        self.assert_instruction(payload, 0x53E, (23, 0, 2, 262))
        self.assert_instruction(payload, 0x54E, (28, 3, 2, 1))

    def test_trade_clear_stages_an_operation_and_waits_for_publication(self) -> None:
        widget = self.payload("widget/tradewidget.lua")
        self.assert_instruction(widget, 0x997, (28, 1, 3, 1))
        self.assert_instruction(widget, 0x269A, (9, 6, 261, 270))
        self.assert_instruction(widget, 0x26A6, (9, 6, 267, 7))
        self.assert_instruction(widget, 0x4C2D, (30, 1, 6, 0))
        self.assert_instruction(widget, 0x3EA2, (13, 7, 7, 267))
        base = self.payload("widget/widgetbaseclass_common.lua")
        self.assert_instruction(base, 0x433F, (28, 2, 5, 1))


if __name__ == "__main__":
    unittest.main()
