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
- `printmsg.random.rand > (...)` to print a random list element

More language features will be added over time.
