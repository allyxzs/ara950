.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara950 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara950 demo

grafico:
	./bin/ara950 grafico assets/grafico.svg

serve:
	./bin/ara950 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara950 grafico /tmp/ara950-grafico-check.svg
	diff assets/grafico.svg /tmp/ara950-grafico-check.svg
	./bin/ara950 demo > /dev/null
	./bin/ara950 recomendar exemplo/aparelho.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
