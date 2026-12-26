# LifeOS · 像素猫与每日计划

LifeOS 是一款 Windows 桌面应用。用月历安排任务，选一件事开始专注，剩余时间会显示在小猫头顶。完成当天的任务会让小猫攻击本周 Boss，赚到的鱼币能买装备、猫粮和装饰。晚上写下自己的故事，还可以和小猫交换冒险日记。

![橘猫、银渐层、黑猫和奶牛猫的像素预览](cats.png)

[下载 Windows x64 便携版](https://github.com/xiangmu-dev/lifeOS/releases/latest) · [使用说明](使用说明.md) · [自动构建](https://github.com/xiangmu-dev/lifeOS/actions/workflows/windows.yml) · [MIT 许可证](LICENSE)

![LifeOS 主窗口，显示示例委托、个人任务、等级、本周 Boss 和月历](preview.png)

## 第一次使用

1. 如果拿到的是 V0.8.1 便携包，请解压后运行 `LifeOS-v0.8.1.exe`。从 GitHub 下载的源码包请按下方步骤运行。
2. 选择猫咪并为它取名。换电脑时，可直接导入旧电脑导出的数据库。
3. 在月历上选一天，新建任务并设置重复周期和提醒时间。未来日期可以安排任务，到当天才能完成。
4. 打开「专注」，选择 1～180 分钟。头顶计时框支持鼠标穿透，也能从桌宠右键菜单隐藏。
5. 单击小猫摸头，拖动调整位置，右键喂食、陪玩或打开猫屋。每日探索可以获得额外奖励。

**记得喂猫。** 距上次喂食满 3 个自然日会生病，连续 7 天未喂会离世，关闭软件期间也计时。离世后可以重新领养。

关闭主窗口默认收进系统托盘，提醒和专注计时继续运行。从托盘退出会结束当前专注。更多操作见[使用说明](使用说明.md)。

## 和小猫交换日记

点「打开日记」，写下当天的事，再点「写完了，交换日记」。猫咪的短篇冒险会出现在你的日记下方。它会聊起做完的任务、海克斯、装备或本周的讨伐，不会分析你的日记正文。交换过的日记可以按日期重读。

![日记页下方展开的猫咪冒险日记，使用示例存档](preview-journal.png)

## 像素音效和体型商店

摸头会轮流听到三种猫叫。喂饭、玩耍、开包、战斗和翻阅日记各有短音效。顶部的「音效」可以统一静音。

在「商店与规则」或「冒险与装备」中打开「体型商店」，先按桌面实际大小预览，再应用。60%～150% 免费。用鱼币解锁口袋猫、抱枕猫或巨猫之后，可反复切换。

![体型商店中预览抱枕猫](preview-size.png)

## 和桌宠一起冒险

先点 **海克斯开包**。每天从 12 种增益中随机抽出 3 张同品质卡，选中一张后点「确认选择」。例如「连环爪击」让每个任务多给 1 经验，每完成两项还能赚 6 鱼币、追加 10 伤害。只给选定后首次完成的今日任务加成。

![每日海克斯三选一，示例为黄金品质](preview-hex.png)

回到「今天」，单击每日委托或双击自己的任务。猫咪会自动出击，经验条和 Boss 血条随之更新。打开 **冒险与装备** 查看本周弱点和掉落，也可以用鱼币购买武器、护甲、饰品。三件铜叶或三件星辉可以激活套装。截图使用示例存档。

![冒险与装备，猫咪正在挑战苔角巨兽，已集齐铜叶三件套](preview-adventure.png)

## 本地数据与迁移

应用可以离线使用。日记默认收起，打开后自动保存。**数据库和备份含明文日记**，请勿上传到公开仓库或附在问题报告中。

| 本地位置 | 内容 |
| --- | --- |
| `%LOCALAPPDATA%\LifeOS\lifeos.db` | 任务、双方日记、猫咪、体型、物品、每日卡包及讨伐进度 |
| `%LOCALAPPDATA%\LifeOS\backups\` | 最近 7 个使用日的自动备份及恢复前副本 |
| `%LOCALAPPDATA%\LifeOS\settings.json` | 这台电脑的显示和托盘偏好 |

换电脑时，在「设置与备份」中导出存档，在新电脑上导入。导入会替换目标数据库，程序会先保存当前数据的副本，然后退出。重新启动即可。请只导入来源可信且结构兼容的 LifeOS 存档。

## 从源码运行

开发环境为 Windows x64、Python 3.13 和 Tk 8.6。请使用带 Tkinter 的 Python。在项目根目录打开 PowerShell 执行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe lifeos.py
```

源码版与便携版共用当前 Windows 用户的存档。切换前请从托盘退出已运行的版本。

## 测试和构建

测试需要 Windows 图形桌面，会短暂打开窗口。各脚本使用内存或临时数据库。

```powershell
$python = '.\.venv\Scripts\python.exe'
foreach ($test in Get-ChildItem -Path smoke_test.py,test_*.py) {
    & $python $test.FullName
    if ($LASTEXITCODE) { throw $test.Name }
}
```

使用项目自带的构建脚本生成单文件 EXE。

```powershell
python -m pip install --target .buildtools -r requirements.txt pyinstaller==6.22.3
.\build.ps1
```

输出文件为 `dist\LifeOS-v0.8.1.exe`。构建时将 `sounds/` 下的 WAV 一起打包，日常使用不需要联网。调整音符后可运行 `python make_sounds.py` 重新渲染音效，三个猫叫原样保留。

## 代码导航

| 文件 | 职责 |
| --- | --- |
| `lifeos.py` | 应用入口、SQLite、任务、日记与提醒 |
| `planner.py` | 月历、领养引导与猫咪档案 |
| `kitten.py`、`desktop_pet.py` | 养成规则、像素动画和桌宠窗口 |
| `adventure.py`、`adventure_ui.py` | 委托、奖励、等级、讨伐和装备铺 |
| `adventure_art.py`、`hexpack.py` | 原创像素装备、Boss、海克斯开包和选牌 |
| `cat_journal.py`、`journal_ui.py` | 猫咪短篇、去重存档和日记交换 |
| `sound_player.py`、`make_sounds.py` | Windows 异步音效播放与离线乐句制作 |
| `studio.py` | 猫屋、探索、装饰和专注计时 |
| `runtime_win.py` | 托盘、自启、全屏检测、备份与恢复 |

当前桌宠主要适配主显示器，全屏隐藏也只检测主屏。程序使用 Windows API，暂不支持 macOS 和 Linux。
