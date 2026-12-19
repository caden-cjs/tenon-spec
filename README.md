# 榫尺 · Tenon Spec

跨项目研发规范 v0.1 草案；研发规范范式 v0.2 讨论稿见这里维护多层共识、项目接入模板和离线检查工具，不包含运行底座或 Gateway。

业务仓无需 fork：在本仓的项目入口模板中填写要采用的规范提交，合并到业务仓自己的 `AGENTS.md`。规范升级由各项目独立评审，不跟随中央仓 `main` 自动更新。

```bash
cd tenon-spec
python3 -B -m unittest discover -s tools/verify -p 'test_*.py' -v
python3 -B tools/verify/verify.py check-docs .
python3 -B tools/verify/verify.py check-evidence policy/checks.json examples/minimal-app/current.json examples/minimal-app/evidence.json
```

校验器仅用于开发/CI，使用旧起步包已有的 Python 标准库，不增加应用镜像的运行依赖。第三条用模拟数据证明证据形状，成功输出“记录校验通过；未认证 Git/CI/评审，不可作为合并授权”。准许合并必须额外使用平台实际结果，尚未接真实平台。

[跨项目规范](docs/engineering.md) · [规范范式讨论稿](docs/spec-paradigm.md) · [多层级共识](docs/consensus.md) · [校验契约](docs/evidence.md) · [项目接入](templates/project/AGENTS.md) · [底座自带样例](examples/minimal-app/README.md)。
