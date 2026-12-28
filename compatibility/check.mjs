import { readFileSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join } from "node:path";
import { execFileSync } from "node:child_process";
import { WASI } from "node:wasi";
import { createSession } from "../../ruby-wasm/ruby.mjs";

const goRuby = execFileSync(
  "go", ["mod", "download", "-json", "github.com/syumai/go-ruby"],
  { encoding: "utf8" },
);
const specs = process.argv[3] === "--bcrypt-spec";
const root = resolve(process.argv[2]);
const temp = mkdtempSync(join(tmpdir(), "gruby-"));
try {
  execFileSync("unzip", ["-q", join(root, "ruby-stdlib.zip"), "-d", temp]);
  const wasi = new WASI({
    version: "preview1",
    env: { HOME: "/stdlib" },
    preopens: {
      ...(specs ? { "/rspec": resolve(".cache/compat/rspec") } : {}),
      "/logger": resolve(".cache/compat/rspec/logger-1.7.0/lib"),
      "/compat": join(JSON.parse(goRuby).Dir, "internal/compat"),
      "/stdlib": temp,
      "/native": join(root, ".wasmify/gems"),
    },
  });
  const module = new WebAssembly.Module(readFileSync(join(root, "ruby.wasm")));
  const instance = new WebAssembly.Instance(module, wasi.getImportObject());
  wasi.initialize(instance);
  const session = createSession(instance);
  const test = readFileSync(new URL(specs ? "./bcrypt-spec.rb" : "./check.rb", import.meta.url), "utf8");
  const rows = readFileSync(join(root, "extensions.lock"), "utf8")
    .trim()
    .split("\n")
    .filter(Boolean)
    .map((line) => line.split(" "));
  const manifest = rows.map(([name, version, , , feature]) => [
    name,
    version,
    feature,
  ]);
  const result = session.eval(
    "expected = " + JSON.stringify(manifest) + "\n" + test,
  );
  if (!result.ok) throw Error(result.error);
  console.log(result.value);
  session.close();
} finally {
  rmSync(temp, { recursive: true, force: true });
}
