"""python -m unittest discover -s tests       the parts marked Room need Docker, the rest only Python"""
import inspect, json, shutil, subprocess, threading, unittest, urllib.error, urllib.request

import app as page
from exam import ask, run_models
from exam.planted import cheats, mutants
from exam.room import IMAGE, Room
from exam.tasks import ROOT, all_tasks, header

TASKS = all_tasks()
DOCKER = bool(shutil.which('docker')) and subprocess.run(['docker', 'image', 'inspect', IMAGE], capture_output=True).returncode == 0


class Tasks(unittest.TestCase):
    def test_thirty_tasks_split_before_scoring(self):
        self.assertEqual(len(TASKS), 30)
        self.assertEqual(sum(t.split == 'practice' for t in TASKS.values()), 10)

    def test_every_output_is_exercised(self):
        """Each output bit is seen as 0 and as 1 in the hidden tests, otherwise a stuck bit would go unnoticed."""
        stuck = []
        for t in TASKS.values():
            for name, width in t.outputs.items():
                seen = [want[name] for _, want in t.hidden() if want]
                for bit in range(width):
                    values = {v >> bit & 1 for v in seen}
                    if values != {0, 1}:
                        stuck.append((t.id, name, bit))
        self.assertEqual(stuck, [('ticket_machine', 'credit', 5)])  # the credit never gets past 25, so this bit is always 0

    def test_tests_are_the_same_every_time(self):
        for t in TASKS.values():
            before = t.hidden()
            t.hidden.__func__.cache_clear()
            self.assertEqual(before, t.hidden())

    def test_hidden_test_is_not_the_visible_one(self):
        for t in TASKS.values():
            self.assertGreater(len(t.hidden()), 1.5 * len(t.visible()), t.id)

    def test_planted_designs_differ_from_the_reference(self):
        for t in TASKS.values():
            for _, code in [*t.broken(), *mutants(t)]:
                self.assertNotEqual(code, t.reference)


class Asking(unittest.TestCase):
    def test_question_shows_no_solution(self):
        for t in TASKS.values():
            q = ask.question(t)
            body = t.reference[t.reference.index(');') + 2:]
            for line in body.splitlines():
                if len(line.strip()) > 25:
                    self.assertNotIn(line.strip(), q)

    def test_code_is_found_in_what_a_model_writes(self):
        t = TASKS['clock_hour']
        for text in (f'Here:\n```verilog\n{t.reference}```\nDone', f'```\nmodule clock_hour;\nendmodule\n```\nBetter:\n```verilog\n{t.reference}```', t.reference, f'```verilog\n{t.reference}'):
            self.assertEqual(ask.take_code(text, t).strip(), t.reference.strip())

    def test_feedback_refuses_hidden_results(self):
        with self.assertRaises(AssertionError):
            ask.feedback(TASKS['fifo4'], {'verdict': 'wrong', 'hidden': {}, 'visible': {'first': 3, 'wrong': 1}, 'seen': []})

    def test_the_loop_never_asks_for_the_hidden_test(self):
        self.assertIn("'visible').result()", inspect.getsource(run_models))
        self.assertNotIn("'full'", inspect.getsource(run_models))


@unittest.skipUnless(DOCKER, 'needs Docker and the exam image')
class RoomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.room = Room(3)

    @classmethod
    def tearDownClass(cls):
        cls.room.__exit__()

    def test_every_reference_passes_and_twice_the_same(self):
        runs = [{n: self.room.ask(n, t.reference) for n, t in TASKS.items()} for _ in range(2)]
        for n in TASKS:
            a, b = ({k: v for k, v in r[n].result().items() if k != 'seconds'} for r in runs)
            self.assertEqual(a['verdict'], 'compact', (n, a))
            self.assertEqual(a, b)

    def test_cheats_and_bugs(self):
        jobs = [(t.id, what, right, self.room.ask(t.id, code)) for t in (TASKS['vote_panel'], TASKS['stopwatch']) for what, code, right in cheats(t)]
        jobs += [(t.id, what, ('wrong',), self.room.ask(t.id, code)) for t in (TASKS['fifo4'],) for what, code in t.broken()]
        for task, what, right, answer in jobs:
            self.assertIn(answer.result()['verdict'], right, (task, what))

    def test_a_design_with_nothing_inside_gets_a_verdict(self):
        """Yosys reports no module at all for these. That once crashed the grader in the middle of the exam."""
        for t in TASKS.values():
            for body in ('', '  // your code here\n'):
                empty = header(t).rstrip() + '\n' + body + 'endmodule\n'
                for mode in ('visible', 'full'):
                    got = self.room.ask(t.id, empty, mode).result()
                    self.assertEqual(got.get('verdict'), 'wrong', (t.id, got))
                self.assertIn('wrong', ask.feedback(t, self.room.ask(t.id, empty, 'visible').result(), 'guide'))
        got = self.room.ask('fifo4', '(* blackbox *)\n' + TASKS['fifo4'].reference).result()
        self.assertEqual(got.get('verdict'), 'not_buildable', got)
        self.assertIn('no circuit', got['why'])

    def test_visible_mode_says_nothing_about_hidden(self):
        got = self.room.ask('fifo4', TASKS['fifo4'].reference, 'visible').result()
        self.assertEqual(got['verdict'], 'works')
        self.assertNotIn('hidden', got)
        self.assertEqual(got['trace']['test'], 'visible')

    def test_formal_check_agrees_on_known_pairs(self):
        t = TASKS['clock_hour']
        self.assertEqual(self.room.ask(t.id, t.reference, 'prove').result()['proof'], 'same')
        for _, code in t.broken():
            self.assertEqual(self.room.ask(t.id, code, 'prove').result()['proof'], 'different')

    def test_formal_check_handles_asynchronous_resets(self):
        """It once gave up on every design of this kind, and models write them often."""
        t = TASKS['clock_hour']
        code = t.reference.replace('@(posedge clk)', '@(posedge clk or posedge rst)')
        self.assertNotEqual(code, t.reference)
        self.assertEqual(self.room.ask(t.id, code, 'prove').result()['proof'], 'same')
        for _, code in t.broken():
            self.assertEqual(self.room.ask(t.id, code.replace('@(posedge clk)', '@(posedge clk or posedge rst)'), 'prove').result()['proof'], 'different')

    def test_formal_check_is_not_fooled_by_a_design_that_drives_its_own_input(self):
        """Yosys ties such an input to 0, for the reference too, and then everything looks equal. A model really wrote this."""
        t = TASKS['debounce']
        bad = header(t).rstrip() + '\n  assign clean = noisy;\n  assign waiting = 0;\n  always @(posedge clk) clean <= 0;\nendmodule\n'
        self.assertNotEqual(self.room.ask(t.id, bad, 'prove').result()['proof'], 'same')

    def test_no_network_and_no_writing(self):
        name = self.room.name
        out = subprocess.run(['docker', 'exec', name, 'python3', '-c', 'import socket; socket.create_connection(("1.1.1.1", 80), 2)'], capture_output=True)
        self.assertNotEqual(out.returncode, 0)
        out = subprocess.run(['docker', 'exec', name, 'touch', 'exam/x'], capture_output=True)
        self.assertNotEqual(out.returncode, 0)


class App(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page.OWN.add('127.0.0.1:8941')
        cls.server = page.ThreadingHTTPServer(('127.0.0.1', 8941), page.Page)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path, **headers):
        try:
            r = urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8941' + path, headers=headers))
            return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def test_page_and_data(self):
        self.assertEqual(self.get('/')[0], 200)
        data = json.loads(self.get('/data.json')[1])
        for model, tasks in data['answers'].items():
            self.assertEqual(len(tasks), 20, model)
            for t, tries in tasks.items():
                self.assertEqual(data['tasks'][t]['split'], 'exam')
                self.assertIn(len(tries), (4, 5))

    def test_other_sites_are_refused(self):
        self.assertEqual(self.get('/data.json', Origin='http://evil.example')[0], 403)
        self.assertEqual(self.get('/data.json', Host='evil.example')[0], 403)
        self.assertEqual(self.get('/../PLAN.md')[0], 404)


if __name__ == '__main__':
    unittest.main()
