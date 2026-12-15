.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src bin/ara579

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara579 demo

grafico:
	./bin/ara579 grafico assets/grafico.svg

serve:
	./bin/ara579 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara579 demo > /dev/null
	./bin/ara579 painel exemplo/painel.json --hoje 2026-12-15 > /dev/null
	./bin/ara579 grafico /tmp/grafico-579.svg
	diff assets/grafico.svg /tmp/grafico-579.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
