"""Tests for the generator.

    python3 test_generator.py

Needs pyyaml and jinja2 — the same two `generate.py` needs. Nothing is
downloaded and no model is run, so this works anywhere.

⚠️ **Four tests additionally import and call the generated code**, which needs
`pyhypercycle_aim` installed. They skip cleanly without it, so a plain run
reports 28 tests with 4 skipped. **Run it once in an environment that has the
library** — those four are the only ones that catch a fault which parses and
then raises at import or on the first call.

Every test generates into a throwaway copy of the repository, so the real
`projects/` tree is never touched.

🔑 **The important test is `test_generated_code_has_no_undefined_names`.** Three
of the faults found on 18 December 2026 were of exactly that shape — code that
imports and starts and then dies on the first request, or does not parse at all:

  - `cost` referenced on the plain-text output branch and never assigned;
  - an endpoint named `/removal`, giving `async def /removal(self, request)`;
  - a parameterless GET endpoint reading a JSON body that is not there.

A test that only checked "did it generate a file" would have passed on all
three.
"""

import ast
import asyncio
import builtins
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def generate(project, config=None):
    """Run the real generate.py in a copy of the repo. Returns the copy's path."""
    workdir = tempfile.mkdtemp(prefix="aimgen-test-")
    repo = os.path.join(workdir, "repo")
    shutil.copytree(
        REPO, repo,
        ignore=shutil.ignore_patterns("__pycache__", ".git", "*.pyc"),
    )

    if config is not None:
        project_dir = os.path.join(repo, "projects", project)
        shutil.rmtree(project_dir, ignore_errors=True)
        os.makedirs(project_dir)
        with open(os.path.join(project_dir, "config.yml"), "w") as handle:
            handle.write(config)

    result = subprocess.run(
        [sys.executable, "generate.py", project],
        cwd=repo, capture_output=True, text=True,
    )
    return repo, result


def undefined_names(source):
    """Names a function loads but never binds. Empty is the healthy answer."""
    tree = ast.parse(source)

    module_level = set(dir(builtins))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                module_level.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            module_level.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                for name in ast.walk(target):
                    if isinstance(name, ast.Name):
                        module_level.add(name.id)

    problems = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue

        bound = set(module_level)
        arguments = node.args
        for group in (arguments.posonlyargs, arguments.args, arguments.kwonlyargs):
            bound.update(argument.arg for argument in group)
        if arguments.vararg:
            bound.add(arguments.vararg.arg)
        if arguments.kwarg:
            bound.add(arguments.kwarg.arg)

        for sub in ast.walk(node):
            if isinstance(sub, ast.Assign):
                for target in sub.targets:
                    for name in ast.walk(target):
                        if isinstance(name, ast.Name):
                            bound.add(name.id)
            elif isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                bound.add(sub.name)
            elif isinstance(sub, (ast.Import, ast.ImportFrom)):
                for alias in sub.names:
                    bound.add((alias.asname or alias.name).split(".")[0])
            elif isinstance(sub, ast.comprehension):
                for name in ast.walk(sub.target):
                    if isinstance(name, ast.Name):
                        bound.add(name.id)

        loaded = {
            sub.id for sub in ast.walk(node)
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load)
        }
        missing = loaded - bound
        if missing:
            problems[node.name] = sorted(missing)
    return problems


MINIMAL = """\
doc_url: https://example.com
endpoints:
- documentation: do the thing
  input_method: POST
  is_public: y
  method: predict
  name: Predict
  output: {{label: '', name: result, shim: text, test: '', test_shim: text}}
  request_parameters:
  - {{label: '', name: data, shim: text, test: '"x"', test_shim: text}}
  uri: /predict
model_module: {module}
model_name: {package}
model_object: {object}
model_object_args: ()
project_description: A probe.
project_name: {name}
project_name_camelcase: {camel}
project_port: '4000'
short_model_name: p
"""


def minimal(name="probe-aim", camel="ProbeAim", module="shims.OLS",
            object="OLS", package="statsmodels"):
    return MINIMAL.format(name=name, camel=camel, module=module,
                          object=object, package=package)


class GeneratedCode(unittest.TestCase):

    # Configs the generator refuses, and should: `dummy-aim` predates the
    # current endpoint shape. Pinned as a set rather than tolerated case by
    # case — a config that starts being refused is a regression, and letting
    # any rejection pass is how a broken config hides in a green suite.
    EXPECTED_REJECTIONS = {"dummy-aim"}

    def test_every_committed_config_generates_parsable_python(self):
        projects = sorted(
            entry for entry in os.listdir(os.path.join(REPO, "projects"))
            if os.path.exists(os.path.join(REPO, "projects", entry, "config.yml"))
        )
        self.assertTrue(projects, "no projects found")

        rejected = set()
        for project in projects:
            with self.subTest(project=project):
                repo, result = generate(project)
                try:
                    output = result.stdout + result.stderr
                    self.assertNotIn("Traceback", output,
                                     f"{project}: generate.py crashed instead of "
                                     f"explaining what is wrong")
                    if result.returncode != 0:
                        rejected.add(project)
                        continue
                    # Both files, not just main.py. 15 of 24 generated a test.py
                    # that did not parse while only main.py was checked.
                    for name in ("app/main.py", "test.py"):
                        path = os.path.join(repo, "projects", project, *name.split("/"))
                        self.assertTrue(os.path.exists(path),
                                        f"{project}: {name} was not generated")
                        with open(path) as handle:
                            source = handle.read()
                        try:
                            ast.parse(source)
                        except SyntaxError as exc:
                            self.fail(f"{project}: generated {name} does not parse: {exc}")
                finally:
                    shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

        self.assertEqual(
            rejected, self.EXPECTED_REJECTIONS,
            "the set of configs the generator refuses has changed; if that is "
            "intended, update EXPECTED_REJECTIONS and say why")

    def test_generated_code_has_no_undefined_names(self):
        """The `cost` fault, and anything else shaped like it."""
        for shim in ("text", "map.text", "shims.text.text_and_cost"):
            with self.subTest(output_shim=shim):
                config = minimal().replace("shim: text, test: ''",
                                           f"shim: {shim}, test: ''", 1)
                repo, result = generate("probe-aim", config)
                try:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    with open(os.path.join(repo, "projects", "probe-aim",
                                           "app", "main.py")) as handle:
                        problems = undefined_names(handle.read())
                    self.assertEqual(problems, {},
                                     f"undefined names with output shim {shim}")
                finally:
                    shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_project_with_no_shims_does_not_import_shims(self):
        """`import shims` with no app/shims/ is ModuleNotFoundError at startup."""
        config = minimal(module="statsmodels.api", object="OLS")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            project = os.path.join(repo, "projects", "probe-aim")
            with open(os.path.join(project, "app", "main.py")) as handle:
                source = handle.read()
            self.assertNotIn("import shims", source)
            self.assertFalse(os.path.exists(os.path.join(project, "app", "shims")))
            ast.parse(source)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_free_text_with_quotes_and_newlines_stays_valid(self):
        """The tojson filter, which nothing previously exercised."""
        nasty = 'Say "hi", then\\nbreak \'a\' line \\\\ and stop'
        config = minimal().replace("documentation: do the thing",
                                   f'documentation: {nasty}')
        config = config.replace("project_description: A probe.",
                                f'project_description: {nasty}')
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with open(os.path.join(repo, "projects", "probe-aim",
                                   "app", "main.py")) as handle:
                source = handle.read()
            ast.parse(source)
            self.assertIn('Say \\"hi\\"', source)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_blank_documentation_key_does_not_render_null(self):
        """`documentation:` with nothing after it is present with value None.

        tojson renders None as `null`, which PARSES as Python and then raises
        NameError when the class body runs - so a parse check passes it. This
        asserts on the rendered text as well.
        """
        for blank in ("documentation:", "documentation: ''", 'documentation: ""'):
            with self.subTest(form=blank):
                config = minimal().replace("documentation: do the thing", blank)
                repo, result = generate("probe-aim", config)
                try:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    with open(os.path.join(repo, "projects", "probe-aim",
                                           "app", "main.py")) as handle:
                        source = handle.read()
                    ast.parse(source)
                    self.assertNotIn("null", source,
                                     "a None value reached the template as `null`")
                    self.assertIn('"documentation": ""', source)
                finally:
                    shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_several_parameters_and_labels_render_correctly(self):
        config = minimal().replace(
            "  - {label: '', name: data, shim: text, test: '\"x\"', test_shim: text}",
            "  - {label: '', name: first, shim: text, test: '\"x\"', test_shim: text}\n"
            "  - {label: second, name: second, shim: text, test: '\"y\"', test_shim: text}")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with open(os.path.join(repo, "projects", "probe-aim",
                                   "app", "main.py")) as handle:
                source = handle.read()
            ast.parse(source)
            self.assertIn("self.model.predict(first,second=second)", source)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_positional_parameter_after_a_labelled_one_is_refused(self):
        """`f(x=a, b)` is a SyntaxError, so the config cannot be allowed."""
        config = minimal().replace(
            "  - {label: '', name: data, shim: text, test: '\"x\"', test_shim: text}",
            "  - {label: first, name: first, shim: text, test: '\"x\"', test_shim: text}\n"
            "  - {label: '', name: second, shim: text, test: '\"y\"', test_shim: text}")
        repo, result = generate("probe-aim", config)
        try:
            self.assertNotEqual(result.returncode, 0,
                                "a positional parameter after a labelled one was accepted")
            self.assertIn("keyword argument", result.stdout + result.stderr)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_parameter_name_that_is_not_an_identifier_is_refused(self):
        for bad in ("image-url", "2nd", "with space", "cost"):
            with self.subTest(name=bad):
                config = minimal().replace("name: data", f"name: {bad}")
                repo, result = generate("probe-aim", config)
                try:
                    self.assertNotEqual(result.returncode, 0,
                                        f"parameter name {bad!r} was accepted")
                finally:
                    shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_parameterless_get_does_not_read_a_body(self):
        config = minimal()
        config = config.replace("input_method: POST", "input_method: GET")
        config = config.replace(
            "  request_parameters:\n  - {label: '', name: data, shim: text, "
            "test: '\"x\"', test_shim: text}\n",
            "  request_parameters: []\n")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with open(os.path.join(repo, "projects", "probe-aim",
                                   "app", "main.py")) as handle:
                source = handle.read()
            self.assertNotIn("await request.json()", source,
                             "a GET endpoint with no parameters still reads a body")
            ast.parse(source)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)


class GeneratedTests(unittest.TestCase):
    """The test script the generator writes beside the application."""

    def read(self, repo, project="probe-aim"):
        with open(os.path.join(repo, "projects", project, "test.py")) as handle:
            return handle.read()

    def test_a_project_with_no_shims_does_not_import_shims(self):
        """Importing the package pulls torch and torchaudio onto the host."""
        config = minimal(module="statsmodels.api", object="OLS")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            source = self.read(repo)
            self.assertNotIn("import shims", source)
            ast.parse(source)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_project_with_shims_does_import_them(self):
        repo, result = generate("probe-aim", minimal())
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("import shims", self.read(repo))
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_get_endpoint_is_tested_with_a_get(self):
        config = minimal().replace("input_method: POST", "input_method: GET")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            source = self.read(repo)
            self.assertIn("requests.get(", source)
            self.assertNotIn("requests.post(", source)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)


def library_available():
    return importlib.util.find_spec("pyhypercycle_aim") is not None


class StubRequest:
    """The three things a generated handler touches on a request."""

    def __init__(self, body=None, headers=None):
        self._body = body or {}
        self.headers = headers or {}

    async def json(self):
        return self._body


@unittest.skipUnless(library_available(),
                     "pyhypercycle_aim not installed; run in an environment "
                     "that has it to exercise generated code")
class GeneratedCodeRuns(unittest.TestCase):
    """Import and call generated code, rather than only parsing it.

    🔑 **The gap this closes.** Everything else here reads the generated source.
    That caught a lot, but it passed a `"documentation": null` that parses and
    then raises NameError when the class body is evaluated, and it cannot see a
    fault that only fires when a handler is called. Both shapes are the whole
    point of a generator test.
    """

    def generate_and_import(self, config, returns):
        """Generate, drop in a stub model, and import the result."""
        repo, result = generate("probe-aim", config)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        app = os.path.join(repo, "projects", "probe-aim", "app")
        with open(os.path.join(app, "stubmodel.py"), "w") as handle:
            handle.write(
                "class StubModel:\n"
                "    def __init__(self, *args, **kwargs):\n"
                "        pass\n"
                "    def predict(self, *args, **kwargs):\n"
                f"        return {returns}\n")

        # The generated main.py does `from stubmodel import StubModel`, which
        # lands in sys.modules — so without this a later test imports an earlier
        # test's stub and asserts against the wrong return value. That is how
        # the first version of these tests reported 'x' for every case.
        sys.modules.pop("stubmodel", None)
        sys.modules.pop("generated_main", None)

        sys.path.insert(0, app)
        try:
            spec = importlib.util.spec_from_file_location(
                "generated_main", os.path.join(app, "main.py"))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)       # class body runs here
            return module, repo
        except Exception:
            sys.path.remove(app)
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)
            raise

    def call(self, module, body):
        instance = getattr(module, "ProbeAim")()
        return asyncio.run(instance.Predict(StubRequest(body=body)))

    def exercise(self, returns, body=None):
        config = minimal(module="stubmodel", object="StubModel",
                         package="statsmodels")
        module, repo = self.generate_and_import(config, returns)
        app = os.path.join(repo, "projects", "probe-aim", "app")
        try:
            return self.call(module, body or {"data": [1, 2, 3]})
        finally:
            if app in sys.path:
                sys.path.remove(app)
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def costs_of(self, response):
        """Costs travel in a `costs` HEADER, not in the body.

        util.py:66 — `headers['costs'] = json.dumps(costs)`. Asserting against
        the body is how the first version of these tests failed.
        """
        return json.loads(response.headers["costs"])

    def test_a_model_returning_a_pair_serves_and_reports_its_cost(self):
        response = self.exercise('("the answer", 7)')
        self.assertEqual(json.loads(response.body)["result"], "the answer")
        self.assertEqual(self.costs_of(response)[0]["used"], 7)

    def test_a_model_returning_a_bare_value_serves_and_reports_zero(self):
        response = self.exercise('"just the answer"')
        self.assertEqual(json.loads(response.body)["result"], "just the answer")
        self.assertEqual(self.costs_of(response)[0]["used"], 0)

    def test_the_cost_only_header_short_circuits(self):
        config = minimal(module="stubmodel", object="StubModel")
        module, repo = self.generate_and_import(config, '("x", 1)')
        app = os.path.join(repo, "projects", "probe-aim", "app")
        try:
            instance = getattr(module, "ProbeAim")()
            response = asyncio.run(instance.Predict(
                StubRequest(body={"data": 1}, headers={"cost_only": "1"})))
            payload = json.loads(response.body)
            self.assertIn("costs", payload)
            self.assertNotIn("result", payload)
            # `used` is deliberately absent here: the template sets it only
            # after the cost_only early return, so a quote carries the
            # estimate and not a usage figure.
            self.assertNotIn("used", payload["costs"][0])
        finally:
            if app in sys.path:
                sys.path.remove(app)
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_blank_documentation_does_not_break_the_class_body(self):
        """`"documentation": null` parses, then raises NameError on import."""
        for blank in ("documentation:", "documentation: ''"):
            with self.subTest(form=blank):
                config = minimal(module="stubmodel", object="StubModel").replace(
                    "documentation: do the thing", blank)
                module, repo = self.generate_and_import(config, '("x", 1)')
                app = os.path.join(repo, "projects", "probe-aim", "app")
                if app in sys.path:
                    sys.path.remove(app)
                shutil.rmtree(os.path.dirname(repo), ignore_errors=True)


class Requirements(unittest.TestCase):

    def read(self, repo, project="probe-aim"):
        with open(os.path.join(repo, "projects", project, "requirements.txt")) as handle:
            return [line.strip() for line in handle if line.strip()]

    def test_a_cpu_project_gets_no_torch_and_no_gpu_label(self):
        repo, result = generate("probe-aim", minimal())
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("torch", self.read(repo))
            with open(os.path.join(repo, "projects", "probe-aim", "Dockerfile")) as handle:
                self.assertNotIn("GPUS=", handle.read())
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_transformers_project_gets_torch_and_a_gpu_label(self):
        config = minimal(module="shims.transformers", object="AutoModel",
                         package="transformers")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("torch", self.read(repo))
            with open(os.path.join(repo, "projects", "probe-aim", "Dockerfile")) as handle:
                self.assertIn("GPUS=", handle.read())
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_extra_requirements_are_honoured(self):
        config = minimal() + "extra_requirements: [pillow, 'numpy<2']\n"
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            installed = self.read(repo)
            self.assertIn("pillow", installed)
            self.assertIn("numpy<2", installed)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_the_shim_requirement_map_covers_every_shim(self):
        """The map in lib/requirements.py is a second place to keep in step."""
        sys.path.insert(0, REPO)
        from lib.requirements import SHIM_REQUIREMENTS

        modules = {
            name[:-3] for name in os.listdir(os.path.join(REPO, "shims"))
            if name.endswith(".py") and name != "__init__.py"
        }
        self.assertEqual(modules - set(SHIM_REQUIREMENTS), set(),
                         "shims with no entry in SHIM_REQUIREMENTS — a project "
                         "using one would be generated without its dependencies")
        self.assertEqual(set(SHIM_REQUIREMENTS) - modules, set(),
                         "SHIM_REQUIREMENTS names shims that no longer exist")


class Manifest(unittest.TestCase):

    def read(self, repo, project="probe-aim"):
        import json
        with open(os.path.join(repo, "projects", project, "manifest.json")) as handle:
            return json.load(handle)

    def test_the_licence_is_not_claimed_on_the_authors_behalf(self):
        repo, result = generate("probe-aim", minimal())
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = self.read(repo)
            self.assertEqual(manifest["license"], "unspecified")
            self.assertEqual(manifest["terms_of_service"], "")
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_the_licence_and_terms_come_from_the_config(self):
        config = (minimal()
                  + "license: Apache-2.0\n"
                  + "terms_of_service: https://example.org/terms\n"
                  + "version: '2.1'\n")
        repo, result = generate("probe-aim", config)
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = self.read(repo)
            self.assertEqual(manifest["license"], "Apache-2.0")
            self.assertEqual(manifest["terms_of_service"], "https://example.org/terms")
            self.assertEqual(manifest["version"], "2.1")
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)


class ProjectShims(unittest.TestCase):

    def test_a_projects_own_shim_is_not_overwritten(self):
        """Several projects hold a model class that exists nowhere else."""
        repo, result = generate("probe-aim", minimal())
        try:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            shim = os.path.join(repo, "projects", "probe-aim", "app", "shims", "OLS.py")
            with open(shim, "a") as handle:
                handle.write("\nclass MyVeryOwnModel:\n    pass\n")

            result = subprocess.run(
                [sys.executable, "generate.py", "probe-aim"],
                cwd=repo, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with open(shim) as handle:
                self.assertIn("MyVeryOwnModel", handle.read(),
                              "regenerating destroyed the project's own model class")
            self.assertIn("Keeping", result.stdout)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)

    def test_a_missing_shim_module_fails_with_an_explanation(self):
        config = minimal(module="shims.nosuchthing", object="Nope")
        repo, result = generate("probe-aim", config)
        try:
            self.assertNotEqual(result.returncode, 0, "a missing shim should fail")
            self.assertIn("does not exist", result.stdout + result.stderr)
            self.assertNotIn("Traceback", result.stdout + result.stderr)
        finally:
            shutil.rmtree(os.path.dirname(repo), ignore_errors=True)


class Validators(unittest.TestCase):

    def setUp(self):
        sys.path.insert(0, REPO)

    def test_an_endpoint_name_must_be_a_python_identifier(self):
        from lib.validation import is_valid_identifier
        self.assertTrue(is_valid_identifier("removal"))
        self.assertTrue(is_valid_identifier("get_voices"))
        self.assertFalse(is_valid_identifier("/removal"))
        self.assertFalse(is_valid_identifier("2fast"))
        self.assertFalse(is_valid_identifier("has space"))

    def test_a_project_name_must_end_in_aim(self):
        from lib.validation import is_valid_project_name
        self.assertTrue(is_valid_project_name("whisper-aim"))
        self.assertFalse(is_valid_project_name("whisper"))

    def arity(self, shim):
        _, module, function = shim.split(".")
        path = os.path.join(REPO, "shims", module + ".py")
        self.assertTrue(os.path.exists(path), f"{path} does not exist")
        with open(path) as handle:
            tree = ast.parse(handle.read())
        found = {
            node.name: len(node.args.args) for node in tree.body
            if isinstance(node, ast.FunctionDef)
        }
        self.assertIn(function, found, f"{shim} is offered but not defined")
        return found[function]

    def test_every_offered_parameter_shim_takes_one_argument(self):
        """Request shims, response shims and input test shims get one argument."""
        from lib.validation import parameters

        for shim in parameters:
            if shim.startswith("shims."):
                with self.subTest(shim=shim):
                    self.assertEqual(
                        self.arity(shim), 1,
                        f"{shim} takes {self.arity(shim)} arguments, but the "
                        f"generated code calls it with one")

    def test_every_offered_output_test_shim_takes_exactly_two(self):
        """An output test shim beginning with shims. gets (expected, response).

        An earlier version of this asserted `in (1, 2)`, which blessed the bug
        it was meant to catch: one-argument shims were offered here and would
        TypeError on the two-argument call.
        """
        from lib.validation import output_test_parameters

        shims_offered = [s for s in output_test_parameters if s.startswith("shims.")]
        self.assertTrue(shims_offered, "no shim is offered as an output test shim")
        for shim in shims_offered:
            with self.subTest(shim=shim):
                self.assertEqual(
                    self.arity(shim), 2,
                    f"{shim} is offered as an output test shim, which the test "
                    f"template calls with two arguments")


if __name__ == "__main__":
    unittest.main(verbosity=2)
