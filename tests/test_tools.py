"""The files that no program of this repo opens by itself: n8n flows, notebooks, starter files and the links of the guides."""
import json
import re
import unittest
from collections import Counter

from tests.test_structure import ROOT, files, read

# ids of credentials, Airtable bases and tables. They belong to one account and say where the data are
IDS = re.compile(r'"(?:app|tbl)[A-Za-z0-9]{14}"|airtable\.com/app\w+')


def flows():
    for name in files():
        if name.endswith(".json"):
            flow = json.loads(read(name))
            if isinstance(flow, dict) and "nodes" in flow and "connections" in flow:
                yield name, flow


class Tools(unittest.TestCase):
    def test_every_n8n_flow_is_complete(self):
        for name, flow in flows():
            with self.subTest(name):
                nodes = Counter(node["name"] for node in flow["nodes"])
                self.assertEqual([node for node, count in nodes.items() if count > 1], [], "Two nodes with the same name")
                used = set(flow["connections"]) | {target["node"] for outputs in flow["connections"].values() for output in outputs.values()
                                                   for targets in output for target in targets or []}
                self.assertEqual(used - set(nodes), set(), "A connection leads to a node that does not exist")
                open_doors = [node["name"] for node in flow["nodes"] if node["type"] == "n8n-nodes-base.webhook"
                              and node["parameters"].get("authentication", "none") == "none"]
                self.assertEqual(open_doors, [], "A webhook without a secret")

    def test_no_n8n_flow_holds_ids_of_an_account(self):
        for name, flow in flows():
            with self.subTest(name):
                self.assertEqual([node["name"] for node in flow["nodes"] if node.get("credentials")], [], "Take out the credentials before you commit")
                self.assertEqual(IDS.findall(read(name)), [])

    def test_python_and_notebooks_can_be_read(self):
        for name in files():
            with self.subTest(name):
                if name.endswith(".py"):
                    compile(read(name), name, "exec")
                elif name.endswith(".ipynb"):
                    for cell in json.loads(read(name))["cells"]:
                        if cell["cell_type"] == "code":  # lines such as %pip are not Python
                            compile(re.sub(r"(?m)^\s*[%!].*$", "", "".join(cell["source"])), f"{name}, {cell['id']}", "exec")

    def test_every_link_in_the_guides_leads_somewhere(self):
        for name in files():
            if name.endswith(".md"):
                text = re.sub(r"```.*?```|`[^`\n]*`", "", read(name), flags=re.S)  # code is not a link
                links = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text)
                for link in links:
                    if not re.match(r"https?:|mailto:|#", link):
                        with self.subTest(file=name, link=link):
                            self.assertTrue(((ROOT / name).parent / link.split("#")[0]).exists())

    def test_every_tool_has_a_short_guide_and_is_in_the_overview(self):
        found = {name.split("/")[1] for name in files() if re.match(r"toolbox/[^/]+/", name)}
        for tool in found:
            with self.subTest(tool):
                self.assertLessEqual(len(read(f"toolbox/{tool}/guide.md").splitlines()), 45)
                self.assertIn(f"]({tool}/guide.md)", read("toolbox/README.md"))


if __name__ == "__main__":
    unittest.main()
