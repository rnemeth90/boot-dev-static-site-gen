import unittest

from htmlnode import HTMLNode

class TestHTMLNode(unittest.TestCase):
    def test_init(self):
        node = HTMLNode("div", "Hello World", [], {"class": "container"})
        self.assertEqual(node.tag, "div")
        self.assertEqual(node.value, "Hello World")
        self.assertEqual(node.children, [])
        self.assertEqual(node.props, {"class": "container"})
    def test_props_to_html(self):
        node = HTMLNode("div", None, None, {"class": "container", "id": "main"})
        props_html = node.props_to_html()
        self.assertIn(' class="container"', props_html)
        self.assertIn(' id="main"', props_html)
    def test_props_to_html_empty(self):
        node = HTMLNode("div", None, None, {})
        props_html = node.props_to_html()
        self.assertEqual(props_html, "")

if __name__ == "__main__":
    unittest.main()
