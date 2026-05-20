const output = document.getElementById("output");
const code = document.getElementById("code");
const runButton = document.getElementById("run");
const examples = document.getElementById("examples");
const loadFileButton = document.getElementById("load-file");
const fileLoader = document.getElementById("fileLoader");

const exampleSources = {
  printvarnumber: `local var1 = "Variable 1"
local var2 = "Variable 2"
printmsg > (var1; var2)
`,
  printlargemsg: `printmsg > (
    "Hello, I am printing a large message. Hope you see this, goodbye friend"
)
`,
  controlflow: `local count = 0

while count < 3 -> (
    if count == 0 -> (
        printmsg > ("count is zero")
    )
    else -> (
        printmsg > ("count is"; count)
    )

    count = count + 1
)
`,
};

let pyodide = null;

async function appendOutput(text) {
  output.textContent = text;
}

async function loadInterpreter() {
  output.textContent = "Loading BronzeScript runtime...";
  pyodide = await loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v0.26.0/full/" });

  const [initSource, interpreterSource] = await Promise.all([
    fetch("./bronzescript/__init__.py").then((res) => res.text()),
    fetch("./bronzescript/interpreter.py").then((res) => res.text()),
  ]);

  try {
    if (!pyodide.FS.analyzePath("/bronzescript").exists) {
      pyodide.FS.mkdir("/bronzescript");
    }
  } catch (error) {
    // ignore if already exists
  }

  pyodide.FS.writeFile("/bronzescript/__init__.py", initSource);
  pyodide.FS.writeFile("/bronzescript/interpreter.py", interpreterSource);

  await pyodide.runPythonAsync(`
import sys
import io
sys.path.insert(0, "/")
from bronzescript.interpreter import BronzeScriptInterpreter, InterpreterError

def run_brnz(source):
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
        BronzeScriptInterpreter().run(source)
        return sys.stdout.getvalue()
    finally:
        sys.stdout = old_stdout
`);

  output.textContent = "Ready. Select an example or type your BronzeScript code and run it.";
}

async function runBronzeScript() {
  if (!pyodide) {
    output.textContent = "Runtime not loaded yet.";
    return;
  }

  const source = code.value;
  output.textContent = "Running...";

  try {
    const result = await pyodide.runPythonAsync(`run_brnz(${JSON.stringify(source)})`);
    output.textContent = result || "(no output)";
  } catch (error) {
    output.textContent = error.toString();
  }
}

function loadExample(name) {
  if (!name) {
    return;
  }
  code.value = exampleSources[name];
}

runButton.addEventListener("click", runBronzeScript);
examples.addEventListener("change", (event) => {
  loadExample(event.target.value);
});
loadFileButton.addEventListener("click", () => fileLoader.click());
fileLoader.addEventListener("change", handleFileSelection);

window.addEventListener("load", async () => {
  code.value = exampleSources.printvarnumber;
  await loadInterpreter();
});

function handleFileSelection(event) {
  const file = event.target.files && event.target.files[0];
  if (!file) {
    return;
  }

  const reader = new FileReader();
  reader.onload = () => {
    code.value = reader.result;
    output.textContent = `Loaded ${file.name}`;
  };
  reader.onerror = () => {
    output.textContent = `Failed to read ${file.name}`;
  };
  reader.readAsText(file, "utf-8");
}
