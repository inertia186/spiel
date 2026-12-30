"""Compile the example stories and drive their native PICO-8 input loops."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from spiel.scene import DEMOS, ENGINE, EXAMPLES, assemble, cartridge, compile_story
from spiel.lives import lives, monkey, record_life, replay

PICO8 = os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
HELPERS = """
local key=-1
function btn(i) return key==i end
function btnp(i) return key==i end
function tap(k)
 key=k
 _update()
 key=-1
 _draw()
end
function ticks(n)
 for i=1,n do
  _update()
  if i%8==0 then flip() end
 end
 _draw()
end
_init()
_draw()
"""
FINISH = """
printh("SPIELER PASS")
_init=nil _update=nil _draw=nil
"""


class SpielerTests(unittest.TestCase):
    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_lives(self):
        with tempfile.TemporaryDirectory() as tmp:
            for demo in DEMOS:
                cart = cartridge(demo)
                self.assertNotIn("spieler lives complete", cart)
                routes = lives(EXAMPLES / demo / f"{demo}.lives.spiel")
                routes["monkey"] = monkey(1, 360), []
                for name, (inputs, checks) in routes.items():
                    with self.subTest(demo=demo, life=name):
                        path = Path(tmp) / f"{demo}-{name}.json"
                        result = record_life(path, cart, demo, name, 1, inputs, checks)
                        self.assertEqual(json.loads(path.read_text()), result)
                        self.assertEqual(len(result["states"]), len(inputs))

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_replay_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "life.json"
            ride = cartridge("ride")
            record = record_life(path, ride, "ride", "stairs", 3, [2] * 30 + [0, 16], [])
            with self.assertRaisesRegex(ValueError, "different Spieler cartridge"):
                replay(cartridge("station"), record)
            with self.assertRaisesRegex(ValueError, "Invalid button tape"):
                replay(ride, dict(record, inputs=[64]))
            with self.assertRaisesRegex(ValueError, "tick 32 expected room=riverbank"):
                replay(ride, dict(record, checks=[[32, "room", "riverbank", "test"]]))
            record["states"][1]["room"] = "changed"
            with self.assertRaisesRegex(ValueError, "diverged on tick 2"):
                replay(ride, record)

    def test_life_syntax(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.spiel"
            path.write_text("life test\n  tap right z\n  wait 2 ticks\n  expect room kitchen\n")
            self.assertEqual(lives(path)["test"][0], [18, 0, 0, 0])
            with self.assertRaisesRegex(ValueError, "unknown declaration"):
                compile_story([path])
            path.write_text("life walk\n  hold left 3 ticks\n  expect target window\n")
            self.assertEqual(lives(path)["walk"][0], [1, 1, 1, 0])
            for step in ("tap jump", "tap x x", "hold right 0 ticks", "hold right 4096 ticks",
                         "hold x x 3 ticks", "wait 4097 ticks", "expect room kitchen"):
                path.write_text(f"life test\n  {step}\n")
                with self.assertRaisesRegex(ValueError, "input.spiel:2"):
                    lives(path)

    def test_sources(self):
        paths = [EXAMPLES / f for f in DEMOS["ride"]]
        for order in (paths, reversed(paths)):
            ride = compile_story(order)
            bank = ride["rooms"]["riverbank"]
            self.assertEqual(bank["walk"], [6, 44])
            self.assertEqual(bank["actions"][1][3], 8)
            self.assertEqual(ride["entities"]["window"]["frames"]["open"], 17)
            kitchen = ride["rooms"]["kitchen"]
            self.assertEqual(kitchen["walk"], [24, 55])
            self.assertEqual(kitchen["uses"]["wrench:pie"][1], 13)
            period, pc, background = kitchen["timers"][0]
            self.assertEqual(background, 1)
            self.assertEqual(period, 180)
            self.assertEqual(ride["code"][pc-1], ["show", "kid", "idle", 8, 80])
        for demo in DEMOS:
            cart = cartridge(demo)
            self.assertEqual(cart.count(ENGINE.read_text()), 1)
            self.assertEqual(cart, cartridge(demo))

    def test_bad_walk(self):
        bank, kitchen = [EXAMPLES / f for f in DEMOS["ride"]]
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "broken.spiel"
            for before, after, reason in (
                ("6 to 44", "44 to 6", "increasing"),
                ("6 to 44", "6 to 121", "0..120"),
                ("6 to 44", "13 to 44", "outside walk interval"),
                ("6 to 44", "6 to 44\n  walk from 4 to 30", "increasing"),
                ("within 8", "within 0", "1..120"),
                ("within 8", "within 121", "1..120"),
                ("within 8", "within 8\n    stop\n  on climb stairs within 9", "duplicate handler"),
            ):
                with self.subTest(after=after):
                    story.write_text(bank.read_text().replace(before, after))
                    with self.assertRaisesRegex(ValueError, rf"broken.spiel:\d+: .*{reason}"):
                        compile_story([story, kitchen])

    def test_bad_sources(self):
        bank, kitchen = [EXAMPLES / f for f in DEMOS["ride"]]
        source = kitchen.read_text()
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "broken.spiel"
            for before, after, reason in (
                ("show window open", "show window opne", "window.opne"),
                ("on open window", "on wave window", "duplicate handler"),
                ("with pie within 13", "with pie within 0", "1..120"),
                ("with pie within 13", "with pie near 13", "expected within"),
                ("with pie within 13", "with pie\n    stop\n  on use wrench with pie within 13", "duplicate handler"),
                ("wait kid", "wait ghost", "missing placement"),
                ("go riverbank", "go attic", "invalid transition"),
                ("clear wave_pending", "go riverbank", "invalid transition"),
                ("emit boat_passes", "emit typo", "unpaired events"),
                ("boat_passes background", "boat_passes unknown", "invalid event mode"),
                ("boat_passes background", "boat_passes cutscene\n    stop\n  on event boat_passes background", "duplicate handler"),
                ("wait kid", "choose", "cannot take input"),
                ("wait kid", "give pie", "change inventory"),
                ("wait kid", "move player to 40 40 over 2 ticks", "cannot control"),
                ("wait kid", "hide player", "cannot control"),
                ("at 48 24", "at 121 24", "0..120"),
                ("on look window within 15", "on look window within 15\n    else", "unmatched else"),
                ("    play player", "     play player", "bad indentation"),
                ("all i can see", "ALL I CAN SEE", "lowercase dialogue"),
                ("on look window", "on gaze_intently window", "verb exceeds"),
            ):
                with self.subTest(after=after):
                    story.write_text(source.replace(before, after))
                    with self.assertRaisesRegex(ValueError, rf"broken.spiel:\d+: .*{reason}"):
                        compile_story([bank, story])

    def native(self, demo, checks, cart=None):
        code, gfx = (cart or cartridge(demo)).split("__gfx__", 1)
        with tempfile.TemporaryDirectory(prefix="spieler-") as tmp:
            path = Path(tmp) / f"{demo}.p8"
            path.write_text(code + HELPERS + checks + FINISH + "__gfx__" + gfx)
            result = subprocess.run([PICO8, "-x", path], capture_output=True, timeout=30)
            output = (result.stdout + result.stderr).decode(errors="replace")
            self.assertEqual(result.returncode, 0, output)
            self.assertIn("SPIELER PASS", output.splitlines(), output)

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_ride(self):
        self.native("ride", """
assert(s.room=="riverbank" and s.frame.window=="idle","first view")
key=0 ticks(10)
assert(s.stage.player.x==6,"left edge")
key=1 ticks(35)
assert(s.stage.player.x==41 and s.target=="window","out of reach")
tap(4)
assert(s.room=="riverbank" and s.task.speaker=="player","look from dock")
key=1 ticks(5)
assert(s.stage.player.x==41,"pause while speaking")
tap(4)
tap(1)
assert(s.stage.player.x==42 and s.target=="stairs","first step in reach")
tap(3)
assert(s.target=="window","choose distant action")
tap(2)
assert(s.target=="stairs","choose climb")
key=1 ticks(8)
assert(s.stage.player.x==44 and s.stage.player.y==100,"right edge")
tap(4)
assert(s.room=="kitchen" and s.target=="stairs" and #s.actions==1,"upstairs")
key=0 ticks(4)
assert(s.stage.player.x==24,"top of stairs")
key=1 ticks(8)
assert(s.target=="stairs" and #s.actions==1,"window out of reach")
tap(1)
assert(s.target=="window" and #s.actions==3,"leave stairs")
key=1 ticks(17)
assert(s.target=="window" and #s.actions==3,"pie out of reach")
tap(1)
assert(s.target=="pie" and s.actions[s.verb][1]=="examine","reach pie")
key=1 ticks(10)
assert(s.stage.player.x==55 and s.target=="pie","stop at counter")
tap(3)
assert(s.target=="window" and s.actions[s.verb][1]=="open","window still in reach")
tap(2)
assert(s.target=="pie","back to pie")
tap(4)
assert(s.task.pages[1][1]=="a perfect apple pie. bolted","examine pie")
tap(4)
key=0 ticks(7)
assert(s.target=="window" and s.actions[s.verb][1]=="open","return to window")
tap(3) tap(4)
assert(s.task.pages[1][1]=="all i can see is me waving.","closed")
tap(4)
ticks(s.timers[1].left-1)
assert(s.stage.kid.hidden,"early boat")
ticks(1)
assert(not s.stage.kid.hidden and s.stage.kid.x==8,"arrival")
ticks(52)
assert(not s.task and s.stage.kid.hidden and not s.flags.waved_back,"no reply")
tap(2) tap(4)
assert(s.frame.window=="open","open")
tap(3) tap(4) tap(4)
assert(s.flags.wave_pending and s.stage.player.anim,"two waves")
ticks(s.timers[1].left+20)
assert(s.stage.kid.x==48 and s.stage.kid.anim and not s.flags.wave_pending,"reply started")
ticks(19)
assert(s.stage.kid.anim and not s.flags.waved_back,"wait for last frame")
ticks(1)
assert(s.flags.waved_back and not s.stage.kid.anim,"reply complete")
ticks(32)
assert(not s.task and s.stage.kid.hidden,"departure")
ticks(s.timers[1].left+20)
assert(not s.stage.kid.anim,"only one reply")
ticks(32)
tap(4)
assert(s.flags.wave_pending,"queued again")
key=0 ticks(15)
assert(s.target=="window" and #s.actions==3,"stairs out of reach")
tap(0)
assert(s.target=="stairs" and s.actions[s.verb][1]=="descend","reach stairs")
tap(4)
assert(s.room=="riverbank" and not s.flags.wave_pending and #s.timers==0,"cleanup")
assert(s.stage.player.x==12 and s.target=="window","return to dock")
tap(4)
assert(s.task.pages[1][1]=="i can smell the pie from","shared window")
tap(4) key=1 ticks(30) tap(4)
assert(s.timers[1].left==180 and s.flags.waved_back and s.frame.window=="open","new visit")
assert(s.stage.player.x==24 and s.target=="stairs","arrive at landing again")
_init()
assert(not s.flags.waved_back and s.frame.window=="idle","new game")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_wrench_reach(self):
        self.native("ride", """
key=0 ticks(6) tap(4)
assert(s.bag.wrench and not visible("wrench"),"take wrench")
key=1 ticks(38) tap(4)
key=1 ticks(26) tap(5)
assert(s.stage.player.x==50 and s.target=="window","outside pie reach")
for action in all(s.actions) do assert(action[3]!="pie","no remote use") end
tap(1)
assert(s.target=="pie" and s.item=="wrench","walk into reach with wrench")
tap(5)
assert(not s.item and s.target=="pie","put wrench away")
tap(3) tap(5)
assert(s.item=="wrench" and s.target=="window","keep chosen target over nearer pie")
tap(5) tap(2)
tap(4)
assert(not s.bag.pie and visible("pie"),"examine alone leaves pie bolted")
tap(4) tap(5) tap(4)
assert(s.bag.pie and s.bag.wrench and not visible("pie"),"unbolt pie")
tap(4)
assert(s.target=="window" and #s.inventory==2,"counter is empty")
_init()
assert(visible("wrench") and not s.bag.pie and not s.bag.wrench,"reset puzzle")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_pie_on_sill(self):
        self.native("ride", """
key=0 ticks(6) tap(4)
key=1 ticks(38) tap(4)
key=1 ticks(31) tap(5) tap(4) tap(4)
tap(4) tap(5) tap(5) tap(4)
assert(s.frame.window=="with_pie" and not s.bag.pie,"place pie")
tap(4)
assert(s.frame.window=="with_pie","opening again keeps pie")
key=0 ticks(31) tap(4)
assert(s.room=="riverbank" and s.frame.window=="with_pie","visible from dock")
key=1 ticks(32) tap(4)
assert(not visible("pie") and not s.flags.pie_noticed,"empty counter on return")
key=1 ticks(24) tap(3) tap(4)
assert(s.flags.wave_pending,"wave over pie")
ticks(s.timers[1].left+20)
assert(s.stage.kid.anim and not s.flags.pie_noticed,"reply first")
ticks(20)
assert(s.flags.waved_back and not s.task and s.caption.speaker=="kid","passenger speaks")
assert(s.stage.kid.x==48 and not s.stage.kid.hidden,"under window")
local lines=s.caption.pages[1]
assert(lines[1].." "..lines[2]=="that's funny. that pie's been missing for twenty years.","mystery")
tap(3) tap(4)
assert(s.task.speaker=="player" and s.caption.speaker=="kid","read while listening")
ticks(88)
assert(not s.caption and s.task.speaker=="player","caption expires without input")
ticks(32)
assert(s.stage.kid.hidden and s.task.speaker=="player","boat moves during dialogue")
tap(4)
key=0 ticks(24) tap(4)
key=1 ticks(32) tap(4)
ticks(232)
assert(s.flags.pie_noticed and not s.task and s.stage.kid.hidden,"only one comment")
_init()
assert(not s.flags.pie_noticed and s.frame.window=="idle","reset mystery")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_boat_controls(self):
        self.native("ride", """
key=1 ticks(30) tap(4)
key=1 ticks(24) tap(4) tap(3)
ticks(s.timers[1].left-1)
key=0 ticks(6)
assert(s.stage.player.x==42 and s.stride==6 and s.stage.kid.x==18,"walk through arrival")
assert(s.actions[s.verb][1]=="wave" and not s.task,"keep the verb")
key=-1 ticks(20)
assert(s.stage.kid.x>48,"boat pulling away")
tap(4)
assert(s.flags.wave_pending,"wave to departing boat")
ticks(46)
assert(s.flags.waved_back and s.stage.kid.hidden and not s.flags.wave_pending,"late reply")
s.frame.window="with_pie"
ticks(s.timers[1].left+20)
assert(s.caption and s.caption.speaker=="kid","caption")
key=0 ticks(18) tap(4)
assert(s.room=="riverbank" and not s.caption and #s.timers==0,"leave during caption")
key=1 ticks(30) tap(4)
ticks(100)
assert(s.stage.kid.hidden and not s.caption,"old boat canceled")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_overlapping_announcements(self):
        art = (EXAMPLES / "station/station.p8").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "overlap.spiel"
            source.write_text("""start platform
actor player sprite 1
actor porter sprite 2
actor announcer sprite 3
room platform
  place player at 16 80
  place porter at 72 80
  place announcer at 96 24
  every 10 ticks emit train
  every 10 ticks emit bags
  on event train background
    say announcer "platform three."
  on event bags background
    move porter to 82 80 over 10 ticks
    say porter "last call for bags."
  on talk porter
    say porter "your ticket?"
""")
            cart = assemble(art, [source])
        self.native("station", """
ticks(10)
assert(s.caption.speaker=="announcer" and s.timers[2].task.move,"both running")
ticks(10)
assert(s.stage.porter.x==82 and s.caption.age==10,"no restart")
tap(4)
assert(s.task.speaker=="porter" and s.caption.speaker=="announcer","foreground dialogue")
ticks(64)
assert(s.caption.speaker=="porter" and s.task.pages[1][1]=="your ticket?","next caption")
tap(4)
assert(not s.task and s.caption.age==1,"dismiss only the foreground")
""", cart)

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_cutscene(self):
        station = EXAMPLES / "station"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "station.spiel"
            original = (station / "station.spiel").read_text()
            source.write_text(original.replace("arrival background", "arrival cutscene"))
            cart = assemble((station / "station.p8").read_text(), [source])
            source.write_text(original.replace("arrival background", "arrival"))
            self.assertEqual(cart, assemble((station / "station.p8").read_text(), [source]))
        self.native("station", """
tap(4) tap(3)
ticks(s.timers[1].left)
assert(s.task.speaker=="announcer" and s.saved.cursor==2,"interrupt")
tap(2) tap(4) tap(4)
assert(s.task.cursor==2 and not s.saved,"choice restored")
tap(4) tap(4) tap(1) tap(4) tap(5) tap(4)
ticks(s.timers[1].left+300)
assert(s.task.speaker=="porter" and s.timers[1].due,"line cannot be interrupted")
tap(4)
assert(s.task.speaker=="announcer" and not s.bag.suitcase,"at line break")
tap(4) tap(4)
assert(s.task.speaker=="porter" and s.bag.suitcase and not s.saved,"resumed")
""", cart)

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_station(self):
        self.native("station", """
tap(4) tap(3)
assert(s.task.cursor==2,"option")
ticks(s.timers[1].left)
assert(s.caption.speaker=="announcer" and s.task.cursor==2 and not s.saved,"still choosing")
tap(2)
assert(s.task.cursor==1,"change answer")
tap(3)
tap(4)
assert(s.task.pages[1][1]=="which way are you facing?","branch")
tap(4) tap(1) tap(4)
assert(s.bag.claim_ticket and not visible("claim_ticket"),"pick up")
tap(5)
assert(s.item=="claim_ticket" and s.target=="porter","apply")
tap(4)
assert(not s.bag.claim_ticket and not s.bag.suitcase,"ticket handed over")
assert(s.caption.pages[1][1]=="the 9 o'clock is on time.","z never advances the pa")
ticks(s.timers[1].left-225)
assert(s.caption.pages[1][1]=="we don't know which day.","automatic second line")
ticks(75)
assert(not s.caption and not s.bag.suitcase,"announcement ends by itself")
ticks(150)
assert(s.task.speaker=="porter" and s.caption.speaker=="announcer","two speakers")
tap(4)
assert(s.task.speaker=="porter" and s.bag.suitcase and not s.saved,"continue")
tap(4)
assert(not s.task and #s.inventory==1 and s.inventory[1]=="suitcase","exactly once")
tap(5) tap(4)
assert(s.task.pages[1][1]=="i'll need a better idea.","fallback")
tap(4) tap(4) tap(4)
assert(s.task.pages[1][1]=="you're holding it.","inventory test")
""")


if __name__ == "__main__":
    unittest.main()
