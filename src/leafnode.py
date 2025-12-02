from htmlnode import HTMLNode


class LeafNode(HTMLNode):
    def __init__(self, tag: str, value: str, props: dict = None):
        if value is None:
            raise ValueError("LeafNode requires a value")
        super().__init__(tag, value, None, props if props is not None else {})

    def to_html(self):
        if self.value is None:
            raise ValueError("LeafNode requires a value")

        if self.tag is None:
            return self.value
        
        props_html = self.props_to_html()
        return f"<{self.tag}{props_html}>{self.value}</{self.tag}>"

    def __repr__(self):
        return f"LeafNode(tag={self.tag}, value={self.value}, props={self.props})"
