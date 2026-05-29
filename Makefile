.PHONY: install test demo serve deck

install:
	uv pip install -e ".[dev]" || pip install -e ".[dev]"

test:
	pytest -m "not integration"

demo:
	clawdguard demo

serve:
	clawdguard serve

deck:
	node scripts/build_deck.js
