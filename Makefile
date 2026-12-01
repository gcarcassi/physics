default:
	python3 tools/build_book.py 

# The book as a graph, read from its LaTeX source (tools/book_graph.py): JSON, Graphviz and a PDF map in build/graph/
graph:
	mkdir -p build/graph
	python3 tools/book_graph.py --json build/graph/graph.json --dot build/graph/graph.dot --md build/graph/book_map.md --pdf build/graph

# The condensed edition: book/tiny_book.pdf
tiny:
	python3 tools/build_book.py --tiny
