"""Compile the example stories and drive their native PICO-8 input loops."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from spiel.scene import DEMOS, ENGINE, EXAMPLES, assemble, cartridge, compile_story
from spiel.lives import checkpoint_errors, lives, monkey, play, record_life, replay, validate_record

PICO8 = os.getenv("PICO8_BIN", "/Applications/PICO-8.app/Contents/MacOS/pico8")
HELPERS = """
local key=-1
local holding=false
function btn(i) return key==i or holding and i==5 end
function btnp(i) return key==i end
function tap(k)
 -- Consecutive confirmations need a neutral tick between presses.
 if k==4 and s.zheld then key=-1 _update() end
 key=k
 _update()
 key=-1
 _draw()
end
function option(k)
 holding=true
 tap(k)
end
function confirm()
 tap(4)
 holding=false
end
function cancel()
 holding=false
 tap(-1)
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
                compact = cartridge(demo, compact=True)
                self.assertNotIn("spieler lives complete", cart)
                routes = lives(EXAMPLES / demo / f"{demo}.lives.spiel")
                routes["monkey"] = monkey(1, 360), []
                for name, (inputs, checks) in routes.items():
                    with self.subTest(demo=demo, life=name):
                        path = Path(tmp) / f"{demo}-{name}.json"
                        result = record_life(path, cart, demo, name, 1, inputs, checks)
                        self.assertEqual(json.loads(path.read_text()), result)
                        self.assertEqual(len(result["states"]), len(inputs))
                        observed = []
                        play(compact, 1, inputs, observed)
                        for tick, (expected, actual) in enumerate(zip(result["states"], observed, strict=True), 1):
                            self.assertEqual(expected, actual, f"compact {demo} {name} tick {tick}")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_trace_frame_on_both_builds(self):
        inputs, _ = lives(EXAMPLES / "ride/ride.lives.spiel")["rail_wave"]
        frames = []
        for compact in (False, True):
            states, steps = [], []
            rows = play(cartridge("ride", compact=compact), 1, inputs[:455],
                        states, steps=steps, capture=True)
            self.assertEqual(states[-1]["flag.waved_back"], "true")
            self.assertEqual(states[-1]["ambient_speaker"], "knight")
            self.assertTrue(steps)
            self.assertEqual(len(rows), 128)
            frames.append(rows)
        self.assertEqual(*frames)

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_compact_dialogue(self):
        lines = ["001", "-2", "s01", "m3", "a0", 'a|b~c^d', 'he said "yes"', r"a\b", "]]", "0x10"]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "words.spiel"
            source.write_text("start a1\nactor player sprite 1\nroom a1\n  place player at 0 0\n"
                              "  after 32767 ticks emit later\n  on event later background\n    stop\n"
                              "  on enter\n" + "".join(f"    say player {json.dumps(v)}\n" for v in lines))
            art = (EXAMPLES / "station/station.p8").read_text()
            game = assemble(art, [source], compact=True)
        checks = 'assert(s.timers[1].left==32767 and s.stage.player.x==0,"numeric operands")\n'
        for v in lines:
            checks += f'assert(s.task.pages[1][1]=={json.dumps(v)},"text") tap(4)\n'
        self.native("station", checks, game)

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_replay_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "life.json"
            ride = cartridge("ride")
            record = record_life(path, ride, "ride", "dock", 3, [0] * 106 + [2, 0, 16], [])
            with self.assertRaisesRegex(ValueError, "different Spieler cartridge"):
                replay(cartridge("station"), record)
            with self.assertRaisesRegex(ValueError, "Invalid button tape"):
                replay(ride, dict(record, inputs=[64]))
            with self.assertRaisesRegex(ValueError, "tick 109 expected room=bend"):
                replay(ride, dict(record, checks=[[109, "room", "bend", "test"]]))
            record["states"][1]["room"] = "changed"
            with self.assertRaisesRegex(ValueError, r"diverged on tick 2\nroom expected changed, got bend"):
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
            path.write_text("life menu\n  press x 2 ticks\n  press x right\n  tap x z\n  expect picker false\n")
            self.assertEqual(lives(path)["menu"][0], [32, 32, 34, 48, 0])
            for step in ("press x 0 ticks", "press x x", "press jump", "tap jump", "tap x x", "hold right 0 ticks", "hold right 4096 ticks",
                         "hold x x 3 ticks", "wait 4097 ticks", "expect room kitchen"):
                path.write_text(f"life test\n  {step}\n")
                with self.assertRaisesRegex(ValueError, "input.spiel:2"):
                    lives(path)

    def test_life_position_and_absence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.spiel"
            path.write_text("life shore\n  wait 1 ticks\n  expect at player 0 120\n  expect absent target\n")
            inputs, checks = lives(path)["shore"]
            state = {"room": "shore", "at.player": "0x0000.0000,0x0078.0000"}
            record = dict(seed=1, inputs=inputs, checks=checks, states=[state])
            validate_record(record)
            self.assertEqual(list(checkpoint_errors(record)), [])
            state.update({"at.player": "0x0000.8000,0x0078.0000", "target": "boat"})
            errors = list(checkpoint_errors(record))
            self.assertIn("test.spiel:3: tick 1 expected at.player=0,120, got 0.5,120", errors[0])
            self.assertIn("test.spiel:4: tick 1 expected target=-, got boat", errors[1])
            del state["at.player"]
            self.assertIn("got -", next(checkpoint_errors(record)))
            with self.assertRaisesRegex(ValueError, "Invalid checkpoint"):
                validate_record(dict(record, checks=[[1, "typo", None, "x"]]))
            for step in ("at player 121 5", "at player 0", "at 3 1 2", "absent itme",
                         "absent flag typo", "absent room", "absent speaker extra"):
                path.write_text(f"life bad\n  tap x\n  expect {step}\n")
                with self.subTest(step=step), self.assertRaisesRegex(ValueError, "test.spiel:3"):
                    lives(path)

    def test_instruction_locations(self):
        for demo in DEMOS:
            paths = [EXAMPLES / f for f in DEMOS[demo]]
            sources = {}
            story = compile_story(paths, source_map=sources)
            self.assertEqual(compile_story(paths), story)
            for pc, instruction in enumerate(story["code"], 1):
                location = sources.get(str(pc))
                if location is None:
                    self.assertIn(instruction[0], ("jump", "stop"))
                    continue
                statement, _, call = location.partition("  via ")
                if call:
                    where, invocation = call.split("  ", 1)
                    file, number = where.rsplit(":", 1)
                    self.assertEqual((EXAMPLES / file).read_text().splitlines()[int(number)-1].strip(), invocation)
                where, text = statement.split("  ", 1)
                file, number = where.rsplit(":", 1)
                self.assertEqual((EXAMPLES / file).read_text().splitlines()[int(number)-1].strip(), text)
                self.assertEqual(instruction[0], text.split()[0])
            for compact in (False, True):
                compiled = {}
                cart = cartridge(demo, compact=compact, source_map=compiled)
                self.assertEqual(cart, cartridge(demo, compact=compact))
                self.assertEqual(compiled, sources)

    def test_sources(self):
        paths = [EXAMPLES / f for f in DEMOS["ride"]]
        for order in (paths, reversed(paths)):
            ride = compile_story(order)
            self.assertEqual(ride["start"], "bend")
            bend = ride["rooms"]["bend"]
            period, pc, background = bend["timers"][0]
            self.assertEqual((period, background), (-1, 1))
            self.assertEqual([t[0] for t in bend["timers"]], [-1, -30, -51])
            self.assertEqual(ride["code"][pc-1][:2], ["if", ["flag", "guest"]])
            self.assertIn(["move", "window", 44, 29, 105], ride["code"])
            bank = ride["rooms"]["riverbank"]
            self.assertEqual(bank["walk"], [6, 94])
            self.assertIn(["go", "riverbank", 94, 100], ride["code"])
            self.assertEqual(ride["rooms"]["bridge"]["walk"], [12, 76, 55, 70])
            self.assertEqual(ride["entities"]["dragon"]["w"], 4)
            self.assertEqual(ride["entities"]["dragon"]["h"], 3)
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
        bank, kitchen, bridge = [EXAMPLES / f for f in DEMOS["ride"]]
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "broken.spiel"
            for before, after, reason in (
                ("on enter background", "on enter\n    stop\n  on enter background", "duplicate entry"),
                ("on enter background", "on enter sideways", "invalid trigger"),
                ("after 30", "after 0", "1..32767"),
                ("after 30", "after 32768", "1..32767"),
                ("after 51 ticks emit breath", "every 2 ticks emit challenge", "invalid timer"),
                ("emit challenge", "emit challenge_missing", "unpaired events"),
                ("move window to", "move player to", "cannot control"),
                ("give wrench", "move wrench to 36 35 over 3 ticks", "actor or object"),
                ("move window to", "say window \"hello\"\n    move window to", "expected actor"),
                ("6 to 94", "94 to 6", "increasing"),
                ("6 to 94", "6 to 121", "0..120"),
                ("6 to 94", "13 to 94", "outside walk interval"),
                ("6 to 94", "6 to 94\n  walk from 4 to 30", "increasing"),
                ("within 8", "within 0", "1..120"),
                ("within 8", "within 121", "1..120"),
                ("within 8", "within 8\n    stop\n  on climb stairs within 9", "duplicate handler"),
            ):
                with self.subTest(after=after):
                    story.write_text(bank.read_text().replace(before, after))
                    with self.assertRaisesRegex(ValueError, rf"broken.spiel:\d+: .*{reason}"):
                        compile_story([story, kitchen, bridge])

    def test_bad_sources(self):
        bank, kitchen, bridge = [EXAMPLES / f for f in DEMOS["ride"]]
        source = kitchen.read_text()
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "broken.spiel"
            for before, after, reason in (
                ('notice "you wave. watch the boats!"', 'notice "' + 'x' * 31 + '"', "exceeds 30"),
                ("wait kid", 'notice "oops"', "requires a player action"),
                ("show window open", "show window opne", "window.opne"),
                ("on open window", "on wave window", "duplicate handler"),
                ("with pie within 13", "with pie within 0", "1..120"),
                ("with pie within 13", "with pie near 13", "expected within"),
                ("with pie within 13", "with pie\n    stop\n  on use wrench with pie within 13", "duplicate handler"),
                ("wait kid", "wait ghost", "missing placement"),
                ("go riverbank", "go attic", "invalid transition"),
                ("go riverbank at 50 100", "go riverbank at 95 100", "arrival outside"),
                ("go riverbank at 50 100", "go riverbank at 94 121", "0..120"),
                ("go riverbank at 50 100", "go riverbank at 50", "expected at"),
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
                        compile_story([bank, story, bridge])

    def test_walk_rectangle(self):
        bank, kitchen, bridge = [EXAMPLES / f for f in DEMOS["ride"]]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "deck.spiel"
            for bounds, reason in (("12 55 to 76 55", "increasing"),
                                   ("12 70 to 76 55", "increasing"),
                                   ("12 0 to 12 70", "increasing"),
                                   ("12 0 to 76 121", "0..120"),
                                   ("12 59 to 76 70", "player outside"),
                                   ("12 55 to 76 70\n  walk from 1 to 90", "increasing")):
                with self.subTest(bounds=bounds):
                    path.write_text(bridge.read_text().replace("12 55 to 76 70", bounds))
                    with self.assertRaisesRegex(ValueError, rf"deck.spiel:\d+: .*{reason}"):
                        compile_story([bank, kitchen, path])
            for point in ("12 54", "77 55", "76 71"):
                path.write_text(bank.read_text().replace("go bridge", f"go bridge at {point}"))
                with self.assertRaisesRegex(ValueError, r"deck.spiel:\d+: .*arrival outside"):
                    compile_story([path, kitchen, bridge])

    def test_bad_sprite_size(self):
        bank, kitchen, bridge = [EXAMPLES / f for f in DEMOS["ride"]]
        with tempfile.TemporaryDirectory() as tmp:
            story = Path(tmp) / "oversize.spiel"
            for before, after, reason in (
                ("size 4 3", "size 0 3", "1..16"),
                ("size 4 3", "size 4", "expected size"),
                ("sprite 32", "sprite 30", "sprite sheet"),
                ("sprite 32", "sprite 224", "sprite sheet"),
                ("size 4 3", "size 4 3\n  frame tail 31", "sprite sheet"),
                ("size 4 3", "size 4 3\n  animation fly every 1 ticks frames 32 31", "sprite sheet"),
                ("photo sprite 26", "photo sprite 26 size 2 1", "expected size"),
            ):
                with self.subTest(after=after):
                    story.write_text(bridge.read_text().replace(before, after))
                    with self.assertRaisesRegex(ValueError, rf"oversize.spiel:\d+: .*{reason}"):
                        compile_story([story, kitchen, bank])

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
    def test_boarding_signs(self):
        self.native("ride", """
-- The sign and the story must agree, whichever objective came first.
for i=0,7 do
 _init()
 enter_room("riverbank",25,100)
 s.flags.waved_back=i%2==1
 s.flags.covered=i%4>=2
 s.bag.photo=i>=4
 local ready=boarding()
 _draw()
 assert((pget(25,78)==10)==ready,"arrow must mark the boat only when ready")
 tap(4)
 assert(s.room=="bend" and (s.flags.guest or false)==ready,"sign matches boarding")
end
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_held_confirm(self):
        # The native stub deliberately reports btnp every tick of a hold.
        self.native("ride", """
ticks(106) tap(1) tap(4)
key=1 ticks(38)
key=4 ticks(20)
assert(s.room=="kitchen" and s.target=="stairs" and s.timers[1].left==161,"holding climb must not descend")
key=-1 ticks(1)
key=4 ticks(20)
assert(s.room=="riverbank","a second press descends once")
""")
        self.native("station", """
key=4 ticks(20)
assert(s.task and s.task.options and s.task.cursor==1,"let the player read the question")
tap(3)
key=4 ticks(20)
assert(s.task and s.task.pages and s.task.pages[1][1]=="which way are you facing?","keep answer")
key=-1 ticks(1)
key=4 ticks(20)
assert(not s.task,"finish without opening conversation again")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_bend(self):
        self.native("ride", """
assert(s.room=="bend" and s.target=="window" and not visible("dock"),"under way")
tap(1) tap(4)
assert(s.task.speaker=="kid" and s.flags.met_kid,"ask about the window")
ticks(27)
assert(not s.caption,"before challenge")
ticks(1)
assert(s.caption.speaker=="knight" and s.task.speaker=="kid","overlapping lines")
ticks(21)
assert(s.stage.dragon.x==120 and s.stage.dragon.anim,"inhale")
ticks(54)
assert(not s.caption and s.stage.window.x>44 and not visible("dock"),"no early exit")
ticks(1)
assert(s.stage.window.x==44 and visible("dock") and visible("guide"),"at the landing")
assert(s.caption.speaker=="guide" and s.task.speaker=="kid","read through stop")
assert(s.stage.dragon.x==84 and s.stage.dragon.anim==story.entities.dragon.animations.inhale,"breath held")
ticks(300)
assert(not s.caption and not s.timers[1].task and s.task.speaker=="kid","no repeat")
tap(4)
assert(s.target=="kid","keep target as dock appears")
tap(0) tap(4)
assert(s.room=="riverbank" and s.flags.ashore,"step off")
key=1 ticks(13) tap(4)
assert(s.room=="bend" and s.stage.window.x==113 and not visible("dock"),"new trip")
ticks(105)
assert(not visible("dock"),"same travel time on return")
ticks(1)
assert(s.caption.pages[1][1]=="you again? mind the gap.","remember returning guest")
assert(s.stage.dragon.anim==story.entities.dragon.animations.roar,"the show goes on")
tap(1) tap(4)
assert(not s.caption and s.room=="riverbank","leave during announcement")
_init()
assert(s.room=="bend" and not s.flags.ashore and not s.flags.met_kid,"new ride")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_ride(self):
        self.native("ride", """
ticks(106) tap(1) tap(4)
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
assert(s.target=="stairs","no hidden verb controls")
option(3)
assert(s.target=="window","choose distant action")
holding=false
tap(4)
assert(s.target=="stairs" and s.room=="riverbank" and not s.task,"release cancels even with z")
key=1 ticks(8)
assert(s.stage.player.x==50 and s.stage.player.y==100,"at stairs")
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
option(3)
assert(s.target=="window" and s.actions[s.verb][1]=="open","window still in reach")
cancel()
assert(s.target=="pie","back to pie")
tap(4)
assert(s.task.pages[1][1]=="a perfect apple pie. bolted","examine pie")
tap(4)
key=0 ticks(7)
assert(s.target=="window" and s.actions[s.verb][1]=="open","return to window")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_kitchen_wave(self):
        self.native("ride", """
enter_room("kitchen")
key=1 ticks(24)
option(3) confirm()
assert(not s.notice and s.task.pages[1][1]=="all i can see is me waving.","closed")
tap(4)
ticks(s.timers[1].left-1)
assert(s.stage.kid.hidden,"early boat")
ticks(1)
assert(not s.stage.kid.hidden and s.stage.kid.x==8,"arrival")
ticks(52)
assert(not s.task and s.stage.kid.hidden and not s.flags.waved_back,"no reply")
tap(4)
assert(s.frame.window=="open","open")
option(3) confirm()
assert(s.notice.text=="you wave. watch the boats!" and s.notice.left==60,"instant feedback")
ticks(5)
option(3) confirm()
assert(s.flags.wave_pending and s.stage.player.anim and s.notice.left==60,"second wave refreshes notice")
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
option(3) confirm()
assert(s.flags.wave_pending,"queued again")
key=0 ticks(15)
assert(s.target=="window" and #s.actions==3,"stairs out of reach")
tap(0)
assert(s.target=="stairs" and s.actions[s.verb][1]=="descend","reach stairs")
tap(4)
assert(s.room=="riverbank" and not s.flags.wave_pending and #s.timers==0,"cleanup")
assert(s.stage.player.x==50 and s.target=="stairs","arrive at foot of stairs")
option(2) confirm()
assert(s.task.pages[1][1]=="i can smell the pie from","shared window")
tap(4) tap(4)
assert(s.timers[1].left==180 and s.flags.waved_back and s.frame.window=="open","new visit")
assert(s.stage.player.x==24 and s.target=="stairs","arrive at landing again")
_init()
assert(not s.flags.waved_back and s.frame.window=="idle","new game")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_wrench_reach(self):
        self.native("ride", """
ticks(106) tap(1) tap(4)
key=0 ticks(6) tap(4)
assert(s.bag.wrench and not visible("wrench"),"take wrench")
key=1 ticks(38) tap(4)
key=1 ticks(26) option(1)
assert(s.stage.player.x==50 and s.target=="window","outside pie reach")
for action in all(s.actions) do assert(action[3]!="pie","no remote use") end
cancel()
tap(1)
assert(s.target=="pie" and not s.item,"walk into reach with empty hands")
option(3) tap(1)
assert(s.item=="wrench" and s.target=="window","keep chosen target over nearer pie")
cancel()
assert(not s.item and s.target=="pie","put wrench away")
tap(4)
assert(not s.bag.pie and visible("pie"),"examine alone leaves pie bolted")
tap(4) option(1) confirm()
assert(s.bag.pie and s.bag.wrench and not visible("pie"),"unbolt pie")
tap(4)
assert(s.target=="window" and #s.inventory==2,"counter is empty")
_init()
ticks(106) tap(1) tap(4)
assert(visible("wrench") and not s.bag.pie and not s.bag.wrench,"reset puzzle")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_pie_on_sill(self):
        self.native("ride", """
ticks(106) tap(1) tap(4)
key=0 ticks(6) tap(4)
key=1 ticks(38) tap(4)
key=1 ticks(31) option(1) confirm() tap(4)
tap(4) option(0) confirm()
assert(s.frame.window=="with_pie" and not s.bag.pie,"place pie")
tap(4)
assert(s.frame.window=="with_pie","opening again keeps pie")
key=0 ticks(31) tap(4)
assert(s.room=="riverbank" and s.frame.window=="with_pie","visible from dock")
tap(4)
assert(not visible("pie") and not s.flags.pie_noticed,"empty counter on return")
key=1 ticks(24) option(3) confirm()
assert(s.flags.wave_pending,"wave over pie")
ticks(s.timers[1].left+20)
assert(s.stage.kid.anim and not s.flags.pie_noticed,"reply first")
ticks(20)
assert(s.flags.waved_back and not s.task and s.caption.speaker=="kid","passenger speaks")
assert(s.stage.kid.x==48 and not s.stage.kid.hidden,"under window")
local lines=s.caption.pages[1]
assert(lines[1].." "..lines[2]=="that's funny. that pie's been missing for twenty years.","mystery")
option(2) confirm()
assert(s.task.speaker=="player" and s.caption.speaker=="kid","read while listening")
ticks(88)
assert(not s.caption and s.task.speaker=="player","caption expires without input")
ticks(32)
assert(s.stage.kid.hidden and s.task.speaker=="player","boat moves during dialogue")
tap(4)
key=0 ticks(24) tap(4)
tap(4)
ticks(232)
assert(s.flags.pie_noticed and not s.task and s.stage.kid.hidden,"only one comment")
_init()
assert(not s.flags.pie_noticed and s.frame.window=="idle","reset mystery")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_boat_controls(self):
        self.native("ride", """
ticks(106) tap(1) tap(4)
key=1 ticks(30) tap(4)
key=1 ticks(24) tap(4)
ticks(s.timers[1].left-1)
key=0 ticks(6)
assert(s.stage.player.x==42 and s.stride==6 and s.stage.kid.x==18,"walk through arrival")
option(3)
ticks(19)
assert(s.actions[s.verb][1]=="wave" and s.picker and not s.task,"keep the verb")
assert(s.stage.kid.x>48,"boat pulling away")
confirm()
assert(s.flags.wave_pending,"wave to departing boat")
ticks(46)
assert(s.flags.waved_back and s.stage.kid.hidden and not s.flags.wave_pending,"late reply")
s.frame.window="with_pie"
ticks(s.timers[1].left+20)
assert(s.caption and s.caption.speaker=="kid","caption")
key=0 ticks(18) tap(4)
assert(s.room=="riverbank" and not s.caption and #s.timers==0,"leave during caption")
assert(s.target=="stairs","can climb again without walking")
tap(4)
ticks(100)
assert(s.stage.kid.hidden and not s.caption,"old boat canceled")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_wave_before_invitation(self):
        self.native("ride", """
-- Take the other puzzle's props on the trip.
ticks(106) tap(1) tap(4)
key=0 ticks(6) tap(4)
key=1 ticks(44) tap(4)
key=1 ticks(31) option(1) confirm() tap(4)
assert(s.bag.wrench and s.bag.pie,"two items")
key=0 ticks(7) tap(4) option(3) confirm()
ticks(s.timers[1].left+40)
assert(s.flags.waved_back and not s.flags.invited,"wave early")
key=0 ticks(24) tap(4)
key=1 ticks(60)
assert(s.stage.player.x==94 and s.target=="bridge","right edge")
tap(4)
key=1 ticks(64)
tap(4) tap(4) tap(4) tap(4) tap(3)
ticks(s.timers[1].left+32)
assert(s.task.cursor==2 and s.caption.speaker=="knight","performance during choice")
ticks(75)
assert(s.stage.dragon.anim and s.task.cursor==2,"roar while choosing")
tap(4)
assert(not s.flags.invited and not s.task,"decline for now")
tap(4) tap(4) tap(4) tap(4) tap(4) tap(4)
assert(s.flags.invited and not s.flags.covered,"accept later")
key=0 ticks(42) tap(4) tap(4) tap(4)
assert(s.task.pages[1][1]=="your boat's ready. hop in.","remembered earlier wave")
tap(4)
key=0 ticks(22) tap(4)
assert(s.room=="riverbank" and s.stage.player.x==94 and not s.caption,"bridge landing")
key=0 ticks(69) tap(4)
ticks(106)
assert(s.flags.guest and visible("arch") and not visible("dock"),"saved seats")
tap(1) tap(4) tap(4) tap(4) tap(4)
assert(s.room=="riverbank" and #s.inventory==3 and s.bag.photo,"keep all three items")
key=1 ticks(13) tap(4)
ticks(106)
assert(visible("dock") and not visible("arch") and not s.flags.guest,"normal service")
assert(visible("dragon") and s.stage.dragon.x==84 and s.stage.dragon.y==17,"back on the bridge")
tap(1) tap(4)
assert(s.room=="riverbank" and s.bag.photo and s.bag.pie,"no repeated ending")
_init()
assert(not s.bag.photo and not s.flags.covered and not s.flags.invited,"reset guest")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_tune_before_invitation(self):
        self.native("ride", """
ticks(106) tap(1) tap(4)
key=0 ticks(6) tap(4)
key=1 ticks(85) option(1)
assert(s.stage.player.x==91 and s.target!="bridge","nut just out of reach")
cancel()
tap(1)
option(1)
assert(s.target=="bridge","nut within reach")
confirm() tap(4) tap(4)
assert(s.frame.bridge=="tuned" and s.bag.wrench and not s.flags.covered,"early tuning")
option(1) confirm()
assert(s.task.pages[1][1]=="any louder and the moon will","already tuned")
tap(4)
key=0 ticks(42) tap(4)
key=1 ticks(24) tap(4) option(3) confirm()
ticks(s.timers[1].left+40)
assert(s.flags.waved_back,"seats reserved")
key=0 ticks(24) tap(4)
key=0 ticks(25) tap(4)
ticks(106)
assert(not s.flags.guest and visible("dock"),"no passenger without an invitation")
tap(1) tap(4)
key=1 ticks(82) tap(4)
assert(s.frame.bridge=="tuned","shared marker")
key=1 ticks(64) tap(4) tap(4) tap(4) tap(4) tap(4)
assert(s.flags.invited and s.flags.covered,"acknowledge earlier solution")
tap(4)
key=0 ticks(64) tap(4)
key=0 ticks(69) tap(4)
ticks(106)
assert(s.flags.guest and s.caption.speaker=="echo","echo performs")
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_bridge_return(self):
        self.native("ride", """
for y=70,55,-1 do
 enter_room("bridge",13,y)
 menu_refresh(0,0)
 tap(0)
 assert(s.target=="bridge" and s.actions[s.verb][1]=="return","left edge y="..y)
 tap(4)
 assert(s.room=="riverbank" and s.stage.player.x==94,"return to bank")
end
""")

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_four_directions(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "area.spiel"
            source.write_text("""start hall
actor player sprite 1
actor porter sprite 2
item ticket sprite 4
item bag sprite 5
room hall
  walk from 0 0 to 30 12
  place player at 15 6
  place porter at 30 0
  place ticket at 0 12
  on take ticket within 1
    give ticket
    give bag
  on talk porter within 2
    say porter "hello."
  on show porter within 2
    say porter "ticket?"
  on use ticket with porter within 2
    remove ticket
    go platform
room platform
  place player at 0 0
  on return player
    go hall at 0 0
""")
            cart = assemble((EXAMPLES / "station/station.p8").read_text(), [source])
        self.native("station", """
local p=s.stage.player
tap(5)
assert(not s.picker and not s.target,"no empty menu")
key=0 ticks(30)
assert(p.x==0 and p.y==6 and not s.target,"left edge")
key=3 ticks(4)
assert(p.y==10 and not s.target,"outside reach on y")
tap(3)
assert(p.y==11 and s.target=="ticket" and s.stride>0,"vertical reach")
key=3 ticks(4)
assert(p.y==12 and s.stride==0,"lower edge")
tap(4)
key=1 ticks(36)
assert(p.x==30 and p.y==12 and not s.target,"right edge")
key=2 ticks(19)
assert(p.y==0 and s.target=="porter","upper edge")
option(3)
assert(s.picker and s.verb==2 and p.y==0,"change action in place")
confirm()
assert(not s.picker and s.task.pages[1][1]=="ticket?","confirm")
tap(4) option(0)
assert(s.item=="bag" and p.x==30,"wrap back to last item")
tap(1)
assert(not s.item,"back to empty hand")
tap(1) cancel()
assert(not s.picker and not s.item and p.x==30 and p.y==0,"cancel")
tap(0)
assert(p.x==29 and not s.item,"walk immediately after cancel")
tap(1)
option(1) confirm()
assert(s.room=="platform" and s.bag.bag and not s.bag.ticket and not s.picker,"use item")
tap(4)
assert(s.room=="hall" and s.stage.player.x==0 and s.stage.player.y==0,"zero arrival")
""", cart)

    @unittest.skipUnless(os.access(PICO8, os.X_OK), "native PICO-8 required")
    def test_one_shot(self):
        art = (EXAMPLES / "station/station.p8").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "once.spiel"
            source.write_text("""start platform
actor player sprite 1
actor porter sprite 2
room platform
  place player at 16 80
  place porter at 72 80
  after 3 ticks emit whistle
  on enter
    say porter "ready?"
  on event whistle cutscene
    say porter "all aboard!"
  on talk porter
    say player "wait."
  on exit porter
    go exit
room exit
  place player at 16 80
  on return player
    go platform
""")
            cart = assemble(art, [source])
        self.native("station", """
ticks(40)
assert(s.timers[1].left==3,"wait for entry")
tap(4) tap(4)
assert(s.timers[1].left==1,"tick before whistle")
ticks(10)
assert(s.timers[1].due and s.task.speaker=="player","wait through dialogue")
tap(4)
assert(s.task.event and s.task.speaker=="porter","run once when free")
tap(4)
ticks(20)
assert(not s.task and s.timers[1].left==0,"do not repeat")
option(3) confirm() tap(4) tap(4)
assert(s.room=="platform" and s.timers[1].left==3,"fresh visit")
option(3) confirm()
ticks(4)
assert(s.room=="exit" and not s.task and #s.timers==0,"cancel on departure")
""", cart)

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
tap(4) tap(4) tap(1) tap(4) option(1) confirm()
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
option(1)
assert(s.item=="claim_ticket" and s.target=="porter","apply")
confirm()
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
option(1) confirm()
assert(s.task.pages[1][1]=="i'll need a better idea.","fallback")
tap(4) tap(4) tap(4)
assert(s.task.pages[1][1]=="you're holding it.","inventory test")
""")


if __name__ == "__main__":
    unittest.main()
