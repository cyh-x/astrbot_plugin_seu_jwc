# SEU教务处信息推送插件

## 简介
本插件为 [AstrBot](https://github.com/Soulter/AstrBot) 平台设计，通过指令获取东南大学教务处网站各栏目的最新文章标题，支持按天数筛选，帮助师生快速掌握教务动态。

## 功能特性
- 📚 **多栏目覆盖**：支持文化素质讲座、教务信息、实践教学、最新动态、教学研究及国际交流（含联合培养、学期交流等子栏目）。
- ⏱️ **时间筛选**：可自定义查询最近几天的文章（默认5天）。
- ⚡ **异步高效**：基于 `aiohttp` 与 `BeautifulSoup` 异步获取并解析网页，不阻塞机器人主线程。
- 🧩 **零配置**：无需额外配置，开箱即用（若网站结构变更，需手动调整解析逻辑）。

## 安装方法
1. 将本插件文件夹放置于 AstrBot 的 `plugins` 目录下。
2. 安装依赖（如 AstrBot 已集成可跳过）：
   ```bash
   pip install aiohttp beautifulsoup4
   ```
3. 重启 AstrBot 或通过管理指令重载插件。

## 命令列表
所有命令均可接受一个可选参数 `[天数]`（整数），若不提供则默认为 **5** 天。

| 主命令 | 子命令 | 说明 | 对应URL |
|--------|--------|------|---------|
| `lecture` | | 文化素质讲座 | https://jwc.seu.edu.cn/cbxx/list.htm |
| `jwxx` | | 教务信息 | https://jwc.seu.edu.cn/jwxx/list.htm |
| `sjjx` | | 实践教学 | https://jwc.seu.edu.cn/sjjx/list.htm |
| `zxdt` | | 最新动态 | https://jwc.seu.edu.cn/zxdt/list.htm |
| `jxyj` | | 教学研究 | https://jwc.seu.edu.cn/jxyj/list.htm |
| `gjjl` | `lhpy` | 国际交流-联合培养 | https://jwc.seu.edu.cn/gj/24752/list.htm |
| `gjjl` | `xqjl` | 国际交流-学期交流 | https://jwc.seu.edu.cn/gj/24753/list.htm |
| `gjjl` | `dqjl` | 国际交流-短期交流 | https://jwc.seu.edu.cn/gj/24754/list.htm |
| `gjjl` | `xmzz` | 国际交流-项目资助 | https://jwc.seu.edu.cn/gj/247551/list.htm |
| `gjjl` | `xjhd` | 国际交流-宣讲活动 | https://jwc.seu.edu.cn/gj/24756/list.htm |

## 使用示例
- `/lecture`  
  查询最近5天的文化素质讲座文章标题。
- `/jwxx 7`  
  查询最近7天的教务信息文章标题。
- `/gjjl lhpy 10`  
  查询最近10天的联合培养信息文章标题。

## 注意事项
- 本插件依赖于东南大学教务处网站的 **HTML 结构**（表格布局），若网站改版可能导致解析失败，届时需根据新结构修改 `parse_articles` 函数。
- 插件默认使用 UTF-8 编码解析网页，若网站编码变更请调整 `fetch_html` 中的 `encoding` 参数。
- 建议不要设置过大的天数（如超过30天），以免返回结果过多影响阅读。

## 作者
**cyh-x**  
如有问题或建议，欢迎提交 Issue 或 Pull Request。

## 许可证
[MIT License](LICENSE)
