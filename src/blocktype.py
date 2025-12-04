from enum import Enum
import re

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

    @staticmethod
    def block_to_blocktype(markdown_block):
        # Input validation
        if markdown_block is None:
            raise ValueError("markdown_block cannot be None")
        if not isinstance(markdown_block, str):
            raise TypeError("markdown_block must be a string")
        if len(markdown_block.strip()) == 0:
            return BlockType.PARAGRAPH
        
        # Use regex for robust pattern matching
        if re.match(r'^#+\s', markdown_block):
            return BlockType.HEADING
        elif re.match(r'^```.*```$', markdown_block, re.DOTALL):
            return BlockType.CODE
        elif re.match(r'^>', markdown_block):
            return BlockType.QUOTE
        elif re.match(r'^-\s', markdown_block):
            return BlockType.UNORDERED_LIST
        elif re.match(r'^\d+\.\s', markdown_block):
            return BlockType.ORDERED_LIST
        else:
            return BlockType.PARAGRAPH


