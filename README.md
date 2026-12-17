# agent-md-linter

Static linter for AI-agent instruction files — `AGENTS.md`, `CLAUDE.md`,
`GEMINI.md`, `.cursorrules`, `.github/muse-instructions.md`.

Your agent ignored a rule? Sometimes the file itself is broken: it points at
a setup guide that was renamed months ago, the same rule is pasted twice and
the copies have drifted, or a `TODO` placeholder is still sitting where the
deployment instructions should be. This tool catches that class of problem.
It does **not** run an LLM and does not judge whether your instructions are
good — only whether they are consistent and point at real things.

## Checks

- **Broken references** (error): backticked paths like `` `docs/setup.md` ``
  and relative markdown links that don't exist relative to the file.
- **Possible secrets** (error): API-key / private-key patterns in the file.
- **Empty file** (error).
- **Duplicate instruction lines** (warning): duplicated rules drift apart.
- **Leftover placeholders** (warning): `TODO` / `TBD` / `FIXME` / …
- **No headings, >300 lines, very long lines** (warnings): structure and
  length affect how reliably agents follow the file.

## Usage

```bash
python3 agent_md_linter.py                 # auto-find instruction files in cwd
python3 agent_md_linter.py AGENTS.md CLAUDE.md
python3 agent_md_linter.py --json AGENTS.md   # for CI
python3 agent_md_linter.py --strict           # warnings fail too
```

Exit code `1` if any error is found, so it drops into CI or a pre-commit hook.
Single file, Python 3.8+, zero dependencies. Try it on `examples/bad/AGENTS.md`
(1 error, 3 warnings) vs `examples/good/AGENTS.md` (clean).

---

# agent-md-linter（中文）

AI 编程助手指令文件的静态检查工具——`AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、
`.cursorrules`、`.github/muse-instructions.md`。

助手不听话，有时是文件本身坏了：引用的 setup 文档早就改名了、同一条规则
复制了两遍且内容已经不一致、部署说明的位置还留着 `TODO`。这个工具查的就是
这一类问题。它**不**调用大模型，也不判断你的指令写得好不好——只查它是否
自洽、引用的东西是否真实存在。

## 检查项

- **失效引用**（错误）：反引号路径如 `` `docs/setup.md` `` 和相对链接指向不存在的文件。
- **疑似密钥**（错误）：文件里出现 API key / 私钥特征。
- **空文件**（错误）。
- **重复指令行**（警告）：重复的规则改一处漏一处。
- **遗留占位符**（警告）：`TODO` / `TBD` / `FIXME` 等。
- **无标题、超过 300 行、超长行**（警告）：结构和长度影响助手遵循的可靠性。

## 用法

```bash
python3 agent_md_linter.py                 # 自动查找当前目录的指令文件
python3 agent_md_linter.py AGENTS.md CLAUDE.md
python3 agent_md_linter.py --json AGENTS.md   # CI 用
python3 agent_md_linter.py --strict           # 警告也算失败
```

发现错误时退出码为 `1`，可直接进 CI 或 pre-commit。单文件、Python 3.8+、
零依赖。可对比 `examples/bad/AGENTS.md`（1 错误 3 警告）与
`examples/good/AGENTS.md`（干净通过）。

MIT License.
