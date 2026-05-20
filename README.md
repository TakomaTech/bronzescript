![BronzeScript logo](logos/bscriptlogo2.png)

BronzeScript (BScript, .brnz) is a multi-paradigm general purpose object oriented programming language which could be used for **ANYTHING.** Browsers, games, software development, and more.
Examples:
============


- Print example
```
printmsg > ("Hello, World")
```


- Printing variables
```
local var1 = "Variable 1"

printmsg > (var1)
```


- Print a large message
```
printmsg >
(
	"Hello, I am printing a large message. Hope you see this, goodbye friend"
)
```


- Randomize print message
```
random = ["Test", "Hi"]

printmsg.random.rand > (random)
```

BronzeScript will have more examples in the future! I am still working on it and looking for ways to make it public.

It would be used for multiple projects in the future too.

Getting started
================

BronzeScript now includes a Python-based interpreter. To run a `.brnz` example:

```bash
python -m bronzescript examples/printvarnumber.brnz
```

Supported features in this initial implementation:

- `printmsg > (...)` for printing values
- `local` variable declarations and regular assignment
- string literals and number literals
- list literals with `["item1", "item2"]`
- arithmetic: `+`, `-`, `*`, `/`, `%`
- boolean expressions: `==`, `!=`, `<`, `<=`, `>`, `>=`, `and`, `or`, `not`
- `if` / `else` control flow with `if condition -> (...)` and `else -> (...)`
- `while` loops with `while condition -> (...)`
- `printmsg.random.rand > (...)` to print a random list element

Example control flow:
```
local count = 0

while count < 3 > (
    if count == 0 > (
        printmsg > ("count is zero")
    )
    else > (
        printmsg > ("count is"; count)
    )

    count = count + 1
)
```

More language features will be added over time.

GitHub Pages demo
=================

A browser-based BronzeScript playground is available in `docs/index.html`. It uses Pyodide to run `.brnz` scripts directly in the browser and is ready for GitHub Pages hosting from the `docs/` folder. The playground can also load local `.brnz` files via the `Load .brnz` button.
