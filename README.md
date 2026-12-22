# LifeOS · 像素猫与每日计划

LifeOS 是一款 Windows 桌面应用。用月历安排任务，选一件事开始专注，剩余时间会显示在小猫头顶。完成当天的任务可以赚鱼币，给猫咪买猫粮和装饰。晚上想记点什么，再打开日记。

![橘猫、银渐层、黑猫和奶牛猫的像素预览](cats.png)

[下载 Windows x64 便携版](https://github.com/xiangmu-dev/lifeOS/releases/latest) · [使用说明](使用说明.md) · [自动构建](https://github.com/xiangmu-dev/lifeOS/actions/workflows/windows.yml) · [MIT 许可证](LICENSE)

![LifeOS 主窗口，左侧显示示例任务，右侧为月历](preview.png)

## 第一次使用

1. 如果拿到的是 V0.6 便携包，请解压后运行 `LifeOS-v0.6.exe`。从 GitHub 下载的源码包请按下方步骤运行。
2. 选择猫咪并为它取名。换电脑时，可直接导入旧电脑导出的数据库。
3. 在月历上选一天，新建任务并设置重复周期和提醒时间。未来日期可以安排任务，到当天才能完成。
4. 打开「专注」，选择 1～180 分钟。头顶计时框支持鼠标穿透，也能从桌宠右键菜单隐藏。
5. 单击小猫摸头，拖动调整位置，右键喂食、陪玩或打开猫屋。每日探索可以获得额外奖励。

**记得喂猫。** 距上次喂食满 3 个自然日会生病，连续 7 天未喂会离世，关闭软件期间也计时。离世后可以重新领养。

关闭主窗口默认收进系统托盘，提醒和专注计时继续运行。从托盘退出会结束当前专注。更多操作见[使用说明](使用说明.md)。

## 本地数据与迁移

应用可以离线使用。日记默认收起，打开后自动保存。**数据库和备份含明文日记**，请勿上传到公开仓库或附在问题报告中。

| 本地位置 | 内容 |
| --- | --- |
| `%LOCALAPPDATA%\LifeOS\lifeos.db` | 任务、日记、猫咪和物品 |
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

输出文件为 `dist\LifeOS-v0.6.exe`。仓库只跟踪源码、素材、文档和测试，发布包可单独放到 GitHub Releases。

## 代码导航

| 文件 | 职责 |
| --- | --- |
| `lifeos.py` | 应用入口、SQLite、任务、日记与提醒 |
| `planner.py` | 月历、领养引导与猫咪档案 |
| `kitten.py`、`desktop_pet.py` | 养成规则、像素动画和桌宠窗口 |
| `studio.py` | 猫屋、探索、装饰和专注计时 |
| `runtime_win.py` | 托盘、自启、全屏检测、备份与恢复 |

当前桌宠主要适配主显示器，全屏隐藏也只检测主屏。程序使用 Windows API，暂不支持 macOS 和 Linux。
