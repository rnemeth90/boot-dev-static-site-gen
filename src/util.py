from textnode import TextType, TextNode
import re

def split_nodes_delimiter(old_nodes, delimiter, text_type):
    """
    node = TextNode("This is text with a `code block` word", TextType.TEXT)
    new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
    """

    nodes = []

    for n in old_nodes:
        if n.text_type != TextType.TEXT:
            nodes.append(n)
        else:
            splt = n.text.split(delimiter)
            if len(splt) % 2 == 0:
                raise Exception("invalid markdown syntax")
            else:
                for s in range(0, len(splt)):
                    if s % 2 == 0:
                        tn = TextNode(text=splt[s], text_type=TextType.TEXT)
                        nodes.append(tn)
                    else:
                        tn = TextNode(text=splt[s], text_type=text_type)
                        nodes.append(tn)
                        
    return nodes

def extract_markdown_images(text):
    if not text:
        raise ValueError("Input text cannot be empty or None")

    pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
    return re.findall(pattern, text)

def extract_markdown_links(text):
    if not text:
        raise ValueError("Input text cannot be empty or None")

    pattern = r'\[([^\]]+)\]\(([^)]+)\)'
    return re.findall(pattern, text)

def split_nodes_image(old_nodes):
    nodes = []
    
    for n in old_nodes:
        if n.text_type != TextType.TEXT:
            nodes.append(n)
        else:
            images = extract_markdown_images(n.text)
            if not images:
                nodes.append(n)
            else:
                text = n.text
                for alt_text, url in images:
                    parts = text.split(f"![{alt_text}]({url})", 1)
                    if parts[0]:
                        nodes.append(TextNode(text=parts[0], text_type=TextType.TEXT))
                    nodes.append(TextNode(text=alt_text, text_type=TextType.IMAGE, url=url))
                    text = parts[1] if len(parts) > 1 else ""
                if text:
                    nodes.append(TextNode(text=text, text_type=TextType.TEXT))
    
    return nodes

def split_nodes_link(old_nodes):
    nodes = []
    
    for n in old_nodes:
        if n.text_type != TextType.TEXT:
            nodes.append(n)
        else:
            links = extract_markdown_links(n.text)
            if not links:
                nodes.append(n)
            else:
                text = n.text
                for link_text, url in links:
                    parts = text.split(f"[{link_text}]({url})", 1)
                    if parts[0]:
                        nodes.append(TextNode(text=parts[0], text_type=TextType.TEXT))
                    nodes.append(TextNode(text=link_text, text_type=TextType.LINK, url=url))
                    text = parts[1] if len(parts) > 1 else ""
                if text:
                    nodes.append(TextNode(text=text, text_type=TextType.TEXT))
    
    return nodes

def text_to_textnodes(text):
    """
    Convert a raw markdown string into a list of TextNode objects.
    
    Processes the text in the following order:
    1. Images (![...](...))
    2. Links ([...](...))
    3. Bold (**...**)
    4. Italic (_..._)
    5. Code (`...`)
    """
    if not text:
        return []
    
    # Start with a single TEXT node containing the entire text
    nodes = [TextNode(text, TextType.TEXT)]
    
    # Split images first (they contain ![ which could conflict with links)
    nodes = split_nodes_image(nodes)
    
    # Split links next
    nodes = split_nodes_link(nodes)
    
    # Split bold text (**)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD_TEXT)
    
    # Split italic text (_)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC_TEXT)
    
    # Split code blocks (`)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE_TEXT)
    
    return nodes
                          
def markdown_to_blocks(markdown):
    md = markdown.split("\n\n")
    cleaned_list = []
    for m in md:
        cleaned = m.strip()
        if cleaned != "":
            cleaned_list.append(cleaned)
    return cleaned_list

def text_to_children(text):
    """Convert text to a list of HTMLNodes by parsing inline markdown."""
    from textnode import text_node_to_html_node
    text_nodes = text_to_textnodes(text)
    html_nodes = []
    for text_node in text_nodes:
        # Handle TEXT type (plain text) - convert to LeafNode with no tag
        if text_node.text_type == TextType.TEXT:
            from leafnode import LeafNode
            html_nodes.append(LeafNode(None, text_node.text))
        else:
            html_nodes.append(text_node_to_html_node(text_node))
    return html_nodes

def heading_to_html_node(block):
    """Convert a heading block to an HTMLNode."""
    from parentnode import ParentNode
    from blocktype import BlockType
    
    # Count the number of # at the start
    count = 0
    for char in block:
        if char == '#':
            count += 1
        else:
            break
    
    # Extract heading text (remove # and space)
    heading_text = block[count:].strip()
    
    # Create tag (h1 to h6)
    tag = f"h{count}"
    
    # Convert text to children
    children = text_to_children(heading_text)
    
    return ParentNode(tag, children, {})

def paragraph_to_html_node(block):
    """Convert a paragraph block to an HTMLNode."""
    from parentnode import ParentNode
    
    # Replace newlines with spaces in paragraphs
    block = block.replace('\n', ' ')
    
    # Convert text to children
    children = text_to_children(block)
    
    return ParentNode("p", children, {})

def code_to_html_node(block):
    """Convert a code block to an HTMLNode (special case - no inline parsing)."""
    from parentnode import ParentNode
    from leafnode import LeafNode
    
    # Find the content between opening ``` and closing ```
    # Handle case where there might be a language identifier on first line
    lines = block.split('\n')
    
    # Remove opening ``` (first line)
    if lines[0].startswith('```'):
        lines = lines[1:]
    
    # Find and remove closing ``` (last line that is just ```)
    # Check if there's a newline before the closing ```
    has_trailing_newline = False
    if lines and lines[-1].strip() == '```':
        # Check if block has \n before the closing ```
        closing_marker_pos = block.rfind('```')
        if closing_marker_pos > 0 and block[closing_marker_pos - 1] == '\n':
            has_trailing_newline = True
        lines = lines[:-1]
    
    # Join with newlines
    code_content = '\n'.join(lines)
    
    # Add trailing newline if there was one before the closing ```
    if has_trailing_newline:
        code_content += '\n'
    
    # Create a LeafNode with <code> tag (no inline parsing)
    code_leaf = LeafNode("code", code_content)
    
    # Wrap in <pre> tag
    return ParentNode("pre", [code_leaf], {})

def quote_to_html_node(block):
    """Convert a quote block to an HTMLNode."""
    from parentnode import ParentNode
    
    # Remove > prefix from each line
    lines = block.split('\n')
    cleaned_lines = []
    for line in lines:
        if line.startswith('>'):
            cleaned_lines.append(line[1:].strip())
        else:
            cleaned_lines.append(line.strip())
    
    # Join lines with newlines
    quote_text = '\n'.join(cleaned_lines)
    
    # Convert text to children
    children = text_to_children(quote_text)
    
    return ParentNode("blockquote", children, {})

def unordered_list_to_html_node(block):
    """Convert an unordered list block to an HTMLNode."""
    from parentnode import ParentNode
    
    # Split by newlines
    lines = block.split('\n')
    
    list_items = []
    for line in lines:
        if line.startswith('- '):
            # Remove - prefix
            item_text = line[2:].strip()
            # Convert text to children
            children = text_to_children(item_text)
            list_items.append(ParentNode("li", children, {}))
    
    return ParentNode("ul", list_items, {})

def ordered_list_to_html_node(block):
    """Convert an ordered list block to an HTMLNode."""
    from parentnode import ParentNode
    import re
    
    # Split by newlines
    lines = block.split('\n')
    
    list_items = []
    for line in lines:
        # Match number. pattern at start
        match = re.match(r'^\d+\.\s', line)
        if match:
            # Remove number. prefix
            item_text = line[match.end():].strip()
            # Convert text to children
            children = text_to_children(item_text)
            list_items.append(ParentNode("li", children, {}))
    
    return ParentNode("ol", list_items, {})

def markdown_to_html_node(markdown):
    """Convert a full markdown document into a single parent HTMLNode."""
    from parentnode import ParentNode
    from blocktype import BlockType
    
    # Split markdown into blocks
    blocks = markdown_to_blocks(markdown)
    
    # Convert each block to HTMLNode
    html_nodes = []
    for block in blocks:
        block_type = BlockType.block_to_blocktype(block)
        
        if block_type == BlockType.HEADING:
            html_nodes.append(heading_to_html_node(block))
        elif block_type == BlockType.CODE:
            html_nodes.append(code_to_html_node(block))
        elif block_type == BlockType.QUOTE:
            html_nodes.append(quote_to_html_node(block))
        elif block_type == BlockType.UNORDERED_LIST:
            html_nodes.append(unordered_list_to_html_node(block))
        elif block_type == BlockType.ORDERED_LIST:
            html_nodes.append(ordered_list_to_html_node(block))
        else:  # PARAGRAPH
            html_nodes.append(paragraph_to_html_node(block))
    
    # Wrap all blocks in a div
    return ParentNode("div", html_nodes, {})

