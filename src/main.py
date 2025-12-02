from textnode import TextNode, TextType

def main():
    t = TextNode( "Hello, World!", TextType.PLAIN_TEXT, None)
    print(t)

if __name__ == "__main__":
    main()
