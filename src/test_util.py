import unittest

from textnode import TextNode, TextType
from util import split_nodes_delimiter, extract_markdown_images, extract_markdown_links, text_to_textnodes, markdown_to_blocks, markdown_to_html_node
from main import extract_title


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_basic_split(self):
        """Test splitting a single TEXT node with delimiter in the middle"""
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE_TEXT),
            TextNode(" word", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_no_delimiter(self):
        """Test node with no delimiter should remain unchanged"""
        node = TextNode("This is plain text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [TextNode("This is plain text", TextType.TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_delimiter_at_start(self):
        """Test delimiter at the beginning of text"""
        node = TextNode("`code` at start", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [
            TextNode("", TextType.TEXT),
            TextNode("code", TextType.CODE_TEXT),
            TextNode(" at start", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_delimiter_at_end(self):
        """Test delimiter at the end of text"""
        node = TextNode("text with `code`", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [
            TextNode("text with ", TextType.TEXT),
            TextNode("code", TextType.CODE_TEXT),
            TextNode("", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_multiple_delimiters(self):
        """Test multiple delimiter pairs in the same text"""
        node = TextNode("This has `code1` and `code2` blocks", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [
            TextNode("This has ", TextType.TEXT),
            TextNode("code1", TextType.CODE_TEXT),
            TextNode(" and ", TextType.TEXT),
            TextNode("code2", TextType.CODE_TEXT),
            TextNode(" blocks", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_non_text_node_passthrough(self):
        """Test that non-TEXT nodes pass through unchanged"""
        node = TextNode("This is bold", TextType.BOLD_TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [TextNode("This is bold", TextType.BOLD_TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_mixed_nodes(self):
        """Test mixing TEXT and non-TEXT nodes"""
        nodes = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold text", TextType.BOLD_TEXT),
            TextNode(" with `code` here", TextType.TEXT),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE_TEXT)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold text", TextType.BOLD_TEXT),
            TextNode(" with ", TextType.TEXT),
            TextNode("code", TextType.CODE_TEXT),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_unclosed_delimiter_error(self):
        """Test that unclosed delimiter raises exception"""
        node = TextNode("This has `unclosed code", TextType.TEXT)
        
        with self.assertRaises(Exception) as context:
            split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        self.assertIn("invalid markdown syntax", str(context.exception))

    def test_empty_text(self):
        """Test empty text node"""
        node = TextNode("", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [TextNode("", TextType.TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_delimiter_only(self):
        """Test text that is just a delimiter"""
        node = TextNode("`", TextType.TEXT)
        
        with self.assertRaises(Exception) as context:
            split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        self.assertIn("invalid markdown syntax", str(context.exception))

    def test_different_delimiter(self):
        """Test with different delimiter (e.g., ** for bold)"""
        node = TextNode("This is **bold** text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD_TEXT)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_delimiter_with_whitespace(self):
        """Test delimiter with whitespace around it"""
        node = TextNode("text ` code ` more text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)
        
        expected = [
            TextNode("text ", TextType.TEXT),
            TextNode(" code ", TextType.CODE_TEXT),
            TextNode(" more text", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_multiple_non_text_nodes(self):
        """Test multiple non-TEXT nodes pass through"""
        nodes = [
            TextNode("Bold", TextType.BOLD_TEXT),
            TextNode("Italic", TextType.ITALIC_TEXT),
            TextNode("Code", TextType.CODE_TEXT),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE_TEXT)
        
        # Should be unchanged
        self.assertEqual(new_nodes, nodes)


class TestExtractMarkdownImages(unittest.TestCase):
    def test_single_image(self):
        """Test extracting a single markdown image"""
        text = "![alt text](https://example.com/image.png)"
        result = extract_markdown_images(text)
        expected = [("alt text", "https://example.com/image.png")]
        self.assertEqual(result, expected)

    def test_multiple_images(self):
        """Test extracting multiple markdown images"""
        text = "![first](https://example.com/img1.png) and ![second](https://example.com/img2.jpg)"
        result = extract_markdown_images(text)
        expected = [
            ("first", "https://example.com/img1.png"),
            ("second", "https://example.com/img2.jpg")
        ]
        self.assertEqual(result, expected)

    def test_empty_alt_text(self):
        """Test image with empty alt text"""
        text = "![](https://example.com/image.png)"
        result = extract_markdown_images(text)
        expected = [("", "https://example.com/image.png")]
        self.assertEqual(result, expected)

    def test_no_images(self):
        """Test text with no images"""
        text = "This is just plain text with no images"
        result = extract_markdown_images(text)
        self.assertEqual(result, [])

    def test_image_with_text_around(self):
        """Test image embedded in text"""
        text = "Check out this image ![cool pic](pic.png) in the middle"
        result = extract_markdown_images(text)
        expected = [("cool pic", "pic.png")]
        self.assertEqual(result, expected)

    def test_image_at_start(self):
        """Test image at the beginning of text"""
        text = "![start](start.png) some text after"
        result = extract_markdown_images(text)
        expected = [("start", "start.png")]
        self.assertEqual(result, expected)

    def test_image_at_end(self):
        """Test image at the end of text"""
        text = "Some text before ![end](end.png)"
        result = extract_markdown_images(text)
        expected = [("end", "end.png")]
        self.assertEqual(result, expected)

    def test_image_with_special_characters(self):
        """Test image with special characters in alt text and URL"""
        text = "![alt-text_with.special](https://example.com/path/to_image-123.png)"
        result = extract_markdown_images(text)
        expected = [("alt-text_with.special", "https://example.com/path/to_image-123.png")]
        self.assertEqual(result, expected)

    def test_link_not_image(self):
        """Test that regular links are not extracted as images"""
        text = "[This is a link](https://example.com) not an image"
        result = extract_markdown_images(text)
        self.assertEqual(result, [])

    def test_mixed_images_and_links(self):
        """Test extracting images when links are also present"""
        text = "![image](img.png) and [link](https://example.com)"
        result = extract_markdown_images(text)
        expected = [("image", "img.png")]
        self.assertEqual(result, expected)

    def test_empty_text(self):
        """Test that empty text raises ValueError"""
        with self.assertRaises(ValueError) as context:
            extract_markdown_images("")
        self.assertIn("empty or None", str(context.exception))

    def test_none_text(self):
        """Test that None text raises ValueError"""
        with self.assertRaises(ValueError) as context:
            extract_markdown_images(None)
        self.assertIn("empty or None", str(context.exception))


class TestExtractMarkdownLinks(unittest.TestCase):
    def test_single_link(self):
        """Test extracting a single markdown link"""
        text = "[link text](https://example.com)"
        result = extract_markdown_links(text)
        expected = [("link text", "https://example.com")]
        self.assertEqual(result, expected)

    def test_multiple_links(self):
        """Test extracting multiple markdown links"""
        text = "[first](https://example.com/page1) and [second](https://example.com/page2)"
        result = extract_markdown_links(text)
        expected = [
            ("first", "https://example.com/page1"),
            ("second", "https://example.com/page2")
        ]
        self.assertEqual(result, expected)

    def test_empty_link_text(self):
        """Test link with empty text - pattern requires at least one character"""
        text = "[]()"
        result = extract_markdown_links(text)
        # The pattern uses + which requires at least one character, so empty brackets won't match
        self.assertEqual(result, [])

    def test_no_links(self):
        """Test text with no links"""
        text = "This is just plain text with no links"
        result = extract_markdown_links(text)
        self.assertEqual(result, [])

    def test_link_with_text_around(self):
        """Test link embedded in text"""
        text = "Check out this [cool link](https://example.com) in the middle"
        result = extract_markdown_links(text)
        expected = [("cool link", "https://example.com")]
        self.assertEqual(result, expected)

    def test_link_at_start(self):
        """Test link at the beginning of text"""
        text = "[start](https://start.com) some text after"
        result = extract_markdown_links(text)
        expected = [("start", "https://start.com")]
        self.assertEqual(result, expected)

    def test_link_at_end(self):
        """Test link at the end of text"""
        text = "Some text before [end](https://end.com)"
        result = extract_markdown_links(text)
        expected = [("end", "https://end.com")]
        self.assertEqual(result, expected)

    def test_link_with_special_characters(self):
        """Test link with special characters in text and URL"""
        text = "[link-text_with.special](https://example.com/path/to_page-123.html)"
        result = extract_markdown_links(text)
        expected = [("link-text_with.special", "https://example.com/path/to_page-123.html")]
        self.assertEqual(result, expected)

    def test_image_also_matches_link_pattern(self):
        """Test that images also match the link pattern (images contain [text](url))"""
        text = "![This is an image](https://example.com/image.png) not a link"
        result = extract_markdown_links(text)
        # Images contain [text](url) which matches the link pattern
        expected = [("This is an image", "https://example.com/image.png")]
        self.assertEqual(result, expected)

    def test_mixed_links_and_images(self):
        """Test extracting links when images are also present - images also match link pattern"""
        text = "[link](https://example.com) and ![image](img.png)"
        result = extract_markdown_links(text)
        # Both links and images match the link pattern
        expected = [
            ("link", "https://example.com"),
            ("image", "img.png")
        ]
        self.assertEqual(result, expected)

    def test_relative_url(self):
        """Test link with relative URL"""
        text = "[relative link](./page.html)"
        result = extract_markdown_links(text)
        expected = [("relative link", "./page.html")]
        self.assertEqual(result, expected)

    def test_empty_text(self):
        """Test that empty text raises ValueError"""
        with self.assertRaises(ValueError) as context:
            extract_markdown_links("")
        self.assertIn("empty or None", str(context.exception))

    def test_none_text(self):
        """Test that None text raises ValueError"""
        with self.assertRaises(ValueError) as context:
            extract_markdown_links(None)
        self.assertIn("empty or None", str(context.exception))


class TestTextToTextNodes(unittest.TestCase):
    def test_example_from_assignment(self):
        """Test the example from the assignment"""
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD_TEXT),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC_TEXT),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE_TEXT),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]
        self.assertEqual(result, expected)

    def test_plain_text(self):
        """Test plain text with no markdown"""
        text = "This is just plain text"
        result = text_to_textnodes(text)
        
        expected = [TextNode("This is just plain text", TextType.TEXT)]
        self.assertEqual(result, expected)

    def test_bold_only(self):
        """Test text with only bold markdown"""
        text = "This is **bold** text"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_italic_only(self):
        """Test text with only italic markdown"""
        text = "This is _italic_ text"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_code_only(self):
        """Test text with only code markdown"""
        text = "This is `code` text"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("code", TextType.CODE_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_image_only(self):
        """Test text with only image markdown"""
        text = "This is an ![image](https://example.com/img.png) here"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is an ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "https://example.com/img.png"),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_link_only(self):
        """Test text with only link markdown"""
        text = "This is a [link](https://example.com) here"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_multiple_bold(self):
        """Test text with multiple bold sections"""
        text = "This is **bold1** and **bold2** text"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold1", TextType.BOLD_TEXT),
            TextNode(" and ", TextType.TEXT),
            TextNode("bold2", TextType.BOLD_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_bold_and_italic(self):
        """Test text with both bold and italic"""
        text = "This is **bold** and _italic_ text"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD_TEXT),
            TextNode(" and ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_image_and_link(self):
        """Test text with both image and link"""
        text = "Check ![image](img.png) and [link](https://example.com)"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("Check ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "img.png"),
            TextNode(" and ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://example.com"),
        ]
        self.assertEqual(result, expected)

    def test_all_types(self):
        """Test text with all markdown types"""
        text = "**Bold** _italic_ `code` ![img](img.png) [link](url.com)"
        result = text_to_textnodes(text)
        
        expected = [
            TextNode("", TextType.TEXT),
            TextNode("Bold", TextType.BOLD_TEXT),
            TextNode(" ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC_TEXT),
            TextNode(" ", TextType.TEXT),
            TextNode("code", TextType.CODE_TEXT),
            TextNode(" ", TextType.TEXT),
            TextNode("img", TextType.IMAGE, "img.png"),
            TextNode(" ", TextType.TEXT),
            TextNode("link", TextType.LINK, "url.com"),
        ]
        self.assertEqual(result, expected)

    def test_empty_string(self):
        """Test empty string"""
        result = text_to_textnodes("")
        self.assertEqual(result, [])

    def test_nested_delimiters(self):
        """Test that delimiters don't interfere with each other"""
        text = "This is **bold with _italic_ inside** text"
        result = text_to_textnodes(text)
        
        # The italic delimiter inside bold should be treated as plain text
        # since bold is processed first
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold with _italic_ inside", TextType.BOLD_TEXT),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(result, expected)

    def test_link_before_image(self):
        """Test that images are processed before links"""
        text = "Check [link](url.com) and ![image](img.png)"
        result = text_to_textnodes(text)
        
        # Images should be processed first, but since they're separate,
        # order shouldn't matter. However, if an image pattern appears
        # in link text, images should be split first.
        expected = [
            TextNode("Check ", TextType.TEXT),
            TextNode("link", TextType.LINK, "url.com"),
            TextNode(" and ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "img.png"),
        ]
        self.assertEqual(result, expected)


class TestMarkdownToBlocks(unittest.TestCase):
    def test_single_block(self):
        """Test markdown with a single block"""
        markdown = "This is a single block"
        result = markdown_to_blocks(markdown)
        expected = ["This is a single block"]
        self.assertEqual(result, expected)

    def test_multiple_blocks(self):
        """Test markdown with multiple blocks separated by newlines"""
        markdown = "Block 1\nBlock 2\nBlock 3"
        result = markdown_to_blocks(markdown)
        expected = ["Block 1\nBlock 2\nBlock 3"]
        self.assertEqual(result, expected)

    def test_empty_string(self):
        """Test empty string"""
        markdown = ""
        result = markdown_to_blocks(markdown)
        expected = []
        self.assertEqual(result, expected)

    def test_leading_whitespace(self):
        """Test markdown with leading whitespace - strip() removes leading whitespace from entire string"""
        markdown = "   Block 1\nBlock 2"
        result = markdown_to_blocks(markdown)
        expected = ["Block 1\nBlock 2"]
        self.assertEqual(result, expected)

    def test_trailing_whitespace(self):
        """Test markdown with trailing whitespace"""
        markdown = "Block 1\nBlock 2   "
        result = markdown_to_blocks(markdown)
        expected = ["Block 1\nBlock 2"]
        self.assertEqual(result, expected)

    def test_leading_and_trailing_whitespace(self):
        """Test markdown with both leading and trailing whitespace - strip() removes both"""
        markdown = "   Block 1\nBlock 2   "
        result = markdown_to_blocks(markdown)
        expected = ["Block 1\nBlock 2"]
        self.assertEqual(result, expected)

    def test_empty_lines(self):
        """Test markdown with empty lines"""
        markdown = "Block 1\n\nBlock 2\n\n\nBlock 3"
        result = markdown_to_blocks(markdown)
        expected = ["Block 1", "Block 2", "Block 3"]
        self.assertEqual(result, expected)

    def test_only_whitespace(self):
        """Test markdown with only whitespace - strip() removes all leading/trailing whitespace"""
        markdown = "   \n  \n   "
        result = markdown_to_blocks(markdown)
        expected = []
        self.assertEqual(result, expected)

    def test_single_newline(self):
        """Test markdown with single newline"""
        markdown = "\n"
        result = markdown_to_blocks(markdown)
        expected = []
        self.assertEqual(result, expected)

    def test_multiple_newlines(self):
        """Test markdown with multiple consecutive newlines - strip() removes leading/trailing newlines"""
        markdown = "\n\n\n"
        result = markdown_to_blocks(markdown)
        expected = []
        self.assertEqual(result, expected)

    def test_block_with_multiline_content(self):
        """Test a block that spans multiple lines"""
        markdown = "Line 1\nLine 2\nLine 3"
        result = markdown_to_blocks(markdown)
        expected = ["Line 1\nLine 2\nLine 3"]
        self.assertEqual(result, expected)

    def test_whitespace_only_string(self):
        """Test string with only whitespace characters"""
        markdown = "   "
        result = markdown_to_blocks(markdown)
        expected = []
        self.assertEqual(result, expected)

    def test_newline_at_start(self):
        """Test markdown starting with newline - strip() removes leading newline"""
        markdown = "\nBlock 1\nBlock 2"
        result = markdown_to_blocks(markdown)
        expected = ["Block 1\nBlock 2"]
        self.assertEqual(result, expected)

    def test_newline_at_end(self):
        """Test markdown ending with newline"""
        markdown = "Block 1\nBlock 2\n"
        result = markdown_to_blocks(markdown)
        expected = ["Block 1\nBlock 2"]
        self.assertEqual(result, expected)

    def test_complex_markdown(self):
        """Test complex markdown with various patterns - strip() removes leading/trailing whitespace"""
        markdown = "  # Heading\n\nParagraph text\n\n- List item 1\n- List item 2  "
        result = markdown_to_blocks(markdown)
        expected = ["# Heading", "Paragraph text", "- List item 1\n- List item 2"]
        self.assertEqual(result, expected)


class TestMarkdownToHtmlNode(unittest.TestCase):
    def test_paragraphs(self):
        """Test converting paragraphs with inline markdown"""
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        """Test code block (no inline parsing)"""
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_headings(self):
        """Test headings of different levels"""
        md = """
# Heading 1

## Heading 2

### Heading 3 with **bold** text
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>Heading 1</h1><h2>Heading 2</h2><h3>Heading 3 with <b>bold</b> text</h3></div>",
        )

    def test_quote(self):
        """Test quote block"""
        md = """
> This is a quote
> with multiple lines
> and **bold** text
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><blockquote>This is a quote\nwith multiple lines\nand <b>bold</b> text</blockquote></div>",
        )

    def test_unordered_list(self):
        """Test unordered list"""
        md = """
- First item
- Second item with **bold**
- Third item with `code`
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>First item</li><li>Second item with <b>bold</b></li><li>Third item with <code>code</code></li></ul></div>",
        )

    def test_ordered_list(self):
        """Test ordered list"""
        md = """
1. First item
2. Second item with **bold**
3. Third item with `code`
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><ol><li>First item</li><li>Second item with <b>bold</b></li><li>Third item with <code>code</code></li></ol></div>",
        )

    def test_mixed_blocks(self):
        """Test mixed block types"""
        md = """
# Heading

This is a paragraph.

- List item 1
- List item 2

> A quote here

```
code block
```
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertIn("<h1>Heading</h1>", html)
        self.assertIn("<p>This is a paragraph.</p>", html)
        self.assertIn("<ul>", html)
        self.assertIn("<blockquote>", html)
        self.assertIn("<pre><code>", html)

    def test_empty_markdown(self):
        """Test empty markdown"""
        md = ""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div></div>")

    def test_paragraph_with_links_and_images(self):
        """Test paragraph with links and images"""
        md = """
This is a [link](https://example.com) and an ![image](https://example.com/img.png)
"""
        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertIn('<a href="https://example.com">link</a>', html)
        self.assertIn('<img src="https://example.com/img.png"  alt="image"></img>', html)


class TestExtractTitle(unittest.TestCase):
    def test_basic_h1(self):
        """Test extracting a basic h1 header"""
        markdown = "# Hello"
        result = extract_title(markdown)
        self.assertEqual(result, "Hello")

    def test_h1_with_whitespace(self):
        """Test h1 header with leading/trailing whitespace"""
        markdown = "#   Hello World   "
        result = extract_title(markdown)
        self.assertEqual(result, "Hello World")

    def test_h1_not_at_start(self):
        """Test h1 header not at the beginning of the file"""
        markdown = "Some text\n\n# Title Here\n\nMore content"
        result = extract_title(markdown)
        self.assertEqual(result, "Title Here")

    def test_multiple_h1_returns_first(self):
        """Test that first h1 header is returned when multiple exist"""
        markdown = "# First Title\n\n# Second Title"
        result = extract_title(markdown)
        self.assertEqual(result, "First Title")

    def test_h1_with_special_characters(self):
        """Test h1 header with special characters"""
        markdown = "# Hello, World! (2024) - Special: Characters"
        result = extract_title(markdown)
        self.assertEqual(result, "Hello, World! (2024) - Special: Characters")

    def test_h1_with_inline_markdown(self):
        """Test h1 header with inline markdown formatting"""
        markdown = "# This is **bold** and _italic_ text"
        result = extract_title(markdown)
        self.assertEqual(result, "This is **bold** and _italic_ text")

    def test_h1_empty_title(self):
        """Test h1 header with only whitespace after #"""
        markdown = "#   "
        result = extract_title(markdown)
        self.assertEqual(result, "")

    def test_no_h1_raises_error(self):
        """Test that ValueError is raised when no h1 header exists"""
        markdown = "This is just regular text\n\n## This is h2\n\nMore text"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertIn("No h1 header found", str(context.exception))

    def test_h2_not_matched(self):
        """Test that h2 header is not matched"""
        markdown = "## This is h2"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertIn("No h1 header found", str(context.exception))

    def test_h1_without_space_not_matched(self):
        """Test that # without space is not matched"""
        markdown = "#Hello (no space)"
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertIn("No h1 header found", str(context.exception))

    def test_empty_markdown(self):
        """Test empty markdown raises error"""
        markdown = ""
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertIn("No h1 header found", str(context.exception))

    def test_whitespace_only_markdown(self):
        """Test markdown with only whitespace raises error"""
        markdown = "   \n  \n   "
        with self.assertRaises(ValueError) as context:
            extract_title(markdown)
        self.assertIn("No h1 header found", str(context.exception))

    def test_h1_at_end_of_file(self):
        """Test h1 header at the end of the file"""
        markdown = "Some content\n\n# Title at End"
        result = extract_title(markdown)
        self.assertEqual(result, "Title at End")

    def test_h1_with_multiple_spaces(self):
        """Test h1 header with multiple spaces after #"""
        markdown = "#    Multiple   Spaces"
        result = extract_title(markdown)
        self.assertEqual(result, "Multiple   Spaces")

    def test_h1_with_newlines_in_title(self):
        """Test h1 header that spans multiple lines (should only match first line)"""
        markdown = "# Title\nwith continuation"
        result = extract_title(markdown)
        self.assertEqual(result, "Title")

    def test_h1_followed_by_h2(self):
        """Test h1 header followed by h2"""
        markdown = "# Main Title\n\n## Subtitle"
        result = extract_title(markdown)
        self.assertEqual(result, "Main Title")

    def test_h1_with_links(self):
        """Test h1 header containing markdown links"""
        markdown = "# Title with [link](url.com)"
        result = extract_title(markdown)
        self.assertEqual(result, "Title with [link](url.com)")

    def test_h1_with_images(self):
        """Test h1 header containing markdown images"""
        markdown = "# Title with ![image](img.png)"
        result = extract_title(markdown)
        self.assertEqual(result, "Title with ![image](img.png)")


if __name__ == "__main__":
    unittest.main()
