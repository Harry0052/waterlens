.PHONY: demo build verify

build:
	PYTHONPATH=src python3 scripts/build_public_demo.py

demo: build
	python3 -m http.server --bind 127.0.0.1 --directory dist 8000

verify: build
	PYTHONPATH=src:scripts python3 -m unittest discover -s tests -p 'open_data_check.py' -v
	node --check demo/app.js
