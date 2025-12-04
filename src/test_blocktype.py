import unittest

from blocktype import BlockType


class TestBlockToBlocktype(unittest.TestCase):
    def test_heading_single_hash(self):
        """Test heading with single #"""
        result = BlockType.block_to_blocktype("# Heading")
        self.assertEqual(result, BlockType.HEADING)

    def test_heading_multiple_hashes(self):
        """Test heading with multiple #"""
        result = BlockType.block_to_blocktype("### Heading")
        self.assertEqual(result, BlockType.HEADING)

    def test_heading_six_hashes(self):
        """Test heading with maximum # (6)"""
        result = BlockType.block_to_blocktype("###### Heading")
        self.assertEqual(result, BlockType.HEADING)

    def test_heading_without_space_not_heading(self):
        """Test that # without space is not a heading"""
        result = BlockType.block_to_blocktype("#not a heading")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_code_block_single_line(self):
        """Test single-line code block"""
        result = BlockType.block_to_blocktype("```code here```")
        self.assertEqual(result, BlockType.CODE)

    def test_code_block_multi_line(self):
        """Test multi-line code block"""
        code_block = "```\ndef hello():\n    print('world')\n```"
        result = BlockType.block_to_blocktype(code_block)
        self.assertEqual(result, BlockType.CODE)

    def test_code_block_with_language(self):
        """Test code block with language identifier"""
        code_block = "```python\nprint('hello')\n```"
        result = BlockType.block_to_blocktype(code_block)
        self.assertEqual(result, BlockType.CODE)

    def test_quote_single_line(self):
        """Test single-line quote"""
        result = BlockType.block_to_blocktype("> This is a quote")
        self.assertEqual(result, BlockType.QUOTE)

    def test_quote_multi_line(self):
        """Test multi-line quote (first line starts with >)"""
        quote = "> This is a quote\n> that spans multiple lines"
        result = BlockType.block_to_blocktype(quote)
        self.assertEqual(result, BlockType.QUOTE)

    def test_unordered_list_single_item(self):
        """Test unordered list with single item"""
        result = BlockType.block_to_blocktype("- List item")
        self.assertEqual(result, BlockType.UNORDERED_LIST)

    def test_unordered_list_multi_item(self):
        """Test unordered list with multiple items"""
        list_block = "- Item 1\n- Item 2\n- Item 3"
        result = BlockType.block_to_blocktype(list_block)
        self.assertEqual(result, BlockType.UNORDERED_LIST)

    def test_unordered_list_without_space(self):
        """Test that - without space is not a list"""
        result = BlockType.block_to_blocktype("-not a list")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_ordered_list_single_digit(self):
        """Test ordered list with single digit"""
        result = BlockType.block_to_blocktype("1. First item")
        self.assertEqual(result, BlockType.ORDERED_LIST)

    def test_ordered_list_double_digit(self):
        """Test ordered list with double digit"""
        result = BlockType.block_to_blocktype("10. Tenth item")
        self.assertEqual(result, BlockType.ORDERED_LIST)

    def test_ordered_list_triple_digit(self):
        """Test ordered list with triple digit"""
        result = BlockType.block_to_blocktype("999. Very high number")
        self.assertEqual(result, BlockType.ORDERED_LIST)

    def test_ordered_list_multi_item(self):
        """Test ordered list with multiple items"""
        list_block = "1. First\n2. Second\n3. Third"
        result = BlockType.block_to_blocktype(list_block)
        self.assertEqual(result, BlockType.ORDERED_LIST)

    def test_ordered_list_without_space(self):
        """Test that number. without space is not a list"""
        result = BlockType.block_to_blocktype("1.not a list")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_ordered_list_without_dot(self):
        """Test that number without dot is not a list"""
        result = BlockType.block_to_blocktype("1 not a list")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_paragraph_plain_text(self):
        """Test plain text paragraph"""
        result = BlockType.block_to_blocktype("This is just a paragraph")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_paragraph_with_punctuation(self):
        """Test paragraph with punctuation"""
        result = BlockType.block_to_blocktype("This is a paragraph. With punctuation!")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_empty_string(self):
        """Test empty string returns paragraph"""
        result = BlockType.block_to_blocktype("")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_whitespace_only(self):
        """Test whitespace-only string returns paragraph"""
        result = BlockType.block_to_blocktype("   ")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_whitespace_with_newlines(self):
        """Test whitespace with newlines returns paragraph"""
        result = BlockType.block_to_blocktype("  \n  \n  ")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_none_input(self):
        """Test that None input raises ValueError"""
        with self.assertRaises(ValueError) as context:
            BlockType.block_to_blocktype(None)
        self.assertIn("cannot be None", str(context.exception))

    def test_non_string_input(self):
        """Test that non-string input raises TypeError"""
        with self.assertRaises(TypeError) as context:
            BlockType.block_to_blocktype(123)
        self.assertIn("must be a string", str(context.exception))

    def test_list_input(self):
        """Test that list input raises TypeError"""
        with self.assertRaises(TypeError) as context:
            BlockType.block_to_blocktype(["not", "a", "string"])
        self.assertIn("must be a string", str(context.exception))

    def test_dict_input(self):
        """Test that dict input raises TypeError"""
        with self.assertRaises(TypeError) as context:
            BlockType.block_to_blocktype({"key": "value"})
        self.assertIn("must be a string", str(context.exception))

    def test_heading_with_leading_whitespace(self):
        """Test heading with leading whitespace"""
        result = BlockType.block_to_blocktype("  # Heading")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_code_block_with_leading_whitespace(self):
        """Test code block with leading whitespace"""
        result = BlockType.block_to_blocktype("  ```code```")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_quote_with_leading_whitespace(self):
        """Test quote with leading whitespace"""
        result = BlockType.block_to_blocktype("  > Quote")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_unordered_list_with_leading_whitespace(self):
        """Test unordered list with leading whitespace"""
        result = BlockType.block_to_blocktype("  - Item")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_ordered_list_with_leading_whitespace(self):
        """Test ordered list with leading whitespace"""
        result = BlockType.block_to_blocktype("  1. Item")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_heading_at_end_of_line(self):
        """Test that # at end of line is not a heading"""
        result = BlockType.block_to_blocktype("This is not a # heading")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_code_block_incomplete(self):
        """Test incomplete code block (only opening)"""
        result = BlockType.block_to_blocktype("```incomplete code")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_code_block_only_closing(self):
        """Test code block with only closing backticks"""
        result = BlockType.block_to_blocktype("incomplete code```")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_quote_in_middle(self):
        """Test > in middle of text"""
        result = BlockType.block_to_blocktype("This is > not a quote")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_dash_in_middle(self):
        """Test - in middle of text"""
        result = BlockType.block_to_blocktype("This is - not a list")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_number_in_middle(self):
        """Test number in middle of text"""
        result = BlockType.block_to_blocktype("This is 1. not a list")
        self.assertEqual(result, BlockType.PARAGRAPH)

    def test_ordered_list_zero(self):
        """Test ordered list starting with 0"""
        result = BlockType.block_to_blocktype("0. Zero item")
        self.assertEqual(result, BlockType.ORDERED_LIST)

    def test_ordered_list_large_number(self):
        """Test ordered list with very large number"""
        result = BlockType.block_to_blocktype("123456789. Very large number")
        self.assertEqual(result, BlockType.ORDERED_LIST)


if __name__ == "__main__":
    unittest.main()
