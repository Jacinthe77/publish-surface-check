# publish-surface-check · 发布面核查

**Does this feature actually exist on this surface? A verified, dated dataset
plus a CLI gate for agents and creators publishing to Chinese platforms.**

「抖音能挂互动空间锚点」这句话是对的，也是没用的：网页创作者中心没有那个入口，
只有 App 发布页有。Agent 照着前半句让用户接管网页浏览器点下拉菜单，就是白费劲。

这个仓库把这类知识做成结构化数据：平台 × 表面（网页/App/创作中心/草稿箱）× 功能，
每条都带核实日期、来源和置信度。查不到就是「未知」，永远不默认放行。

## 安装

```bash
pip install git+https://github.com/Jacinthe77/publish-surface-check
```

需要 Python 3.10+，零第三方依赖。装好后：

```bash
publish-surface-check check --platform douyin --feature interactive-space-anchor
publish-surface-check list
```

不想装也可以直接用仓库里的数据：`data/surfaces.json`。

```bash
publish-surface-check check --platform douyin --feature interactive-space-anchor
# [NO  ] douyin / web-creator-center / interactive-space-anchor
# [YES ] douyin / app-publish-page / interactive-space-anchor
#        how: Publish page -> add tag -> mini program -> ...

publish-surface-check check --platform douyin --feature interactive-space-anchor \
    --surface web-creator-center   # exit code 2: this surface cannot do it
```

退出码给 Agent 和 CI 用：`0` 可行，`2` 该表面明确不支持，`3` 无核实记录（先核实再行动）。

## 为什么是数据集，不是又一个工具

发布工具已经很多了，缺的是**带日期和来源的事实层**：哪个入口在哪个端存在、
哪条自动化路径被平台规则禁止、哪种账号登录不了哪个社区。平台每个月都在改，
所以维护本身就是产品：`stale` 命令列出超过 90 天没复核的条目，CI 校验每条记录
必须有日期、来源和「怎么做」，没有的进不了仓库。

```bash
publish-surface-check validate   # 数据集门禁
publish-surface-check stale      # 哪些条目该复核了
publish-surface-check list
```

## 贡献一条记录

门槛：**你在那个确切的表面上亲自核实过**，或有可引用的创作者实测。
PR 里写清平台、表面、功能、状态、核实日期和来源；二手信息标 `confidence: medium`，
传闻不收。字段规范见 `data/surfaces.json` 现有条目，校验规则在
`src/publish_surface_check/core.py`。

## 路线图

- [ ] MCP server，让 Agent 发布前自动查
- [ ] 覆盖小红书、视频号、B站、TikTok 的更多表面
- [ ] 条目过期自动开 issue 提醒复核

## License

MIT. Dataset entries are factual observations with sources; verify before
relying on any entry older than its re-verification window.
