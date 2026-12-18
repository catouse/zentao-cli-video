# 《湖畔小镇》制作说明

55.8 秒，60 fps，横版 1920 × 1080，竖版 1080 × 1920。两个画幅共享对话时序和立体声配乐，分别设计镜头、帆船路径和文字布局。配乐《湖畔起风了》采用 100 BPM 的轻快节拍，用脉冲波、三角波和轻柔的噪声打击乐合成复古游戏音色。

片中项目负责人请 AI 助手通过 ZenTao CLI 查询湖畔小镇的建设任务。助手读取禅道中的需求与施工图，安排风车安装、展馆建设和夜景照明。两岸亮灯后，镜头推向帆船。电脑照亮了船上的人，露出和对话头像一样的脸。他发出验收消息，助手把三项任务的完成状态同步回禅道。对话、需求、任务编号及结果均为虚构示例。画面由程序逐帧绘制，渲染全程离线，不读取禅道账号或操作项目数据。

![从晨光下的码头到两岸亮灯](../promo/ZenTao-CLI-progress.png)

## 时间线

下表中的源文件均位于 [src/](../src/)。

| 时间 | 场景 | 主要文件 |
| --- | --- | --- |
| 0–4 秒 | 像素聚成 ZenTao CLI 标识，整体缩小并移至左上角。晨光照在湖面，左岸有两座房子和码头，右岸是山林 | brand.py、film.py、portrait.py |
| 4–10 秒 | 查询需求 #86「湖畔小镇」下的三项未完成任务 | actors.py |
| 10–16 秒 | #108 读取任务关联的需求 #86，正午的风车转动，帆船借风向右加速 | lake.py、sailboat.py |
| 16–22 秒 | #109 按施工图建起东岸三座展馆 | stages.py |
| 22–29.88 秒 | #112 补上西岸临水小屋和东岸双塔。太阳落入远山，两岸依次亮灯 | stages.py、daylight.py、lake.py |
| 29.88–31.63 秒 | 镜头向船上的剪影推进，远处的窗灯逐渐虚化，人物转向屏幕 | lake.py、sailboat.py、rider.py |
| 31.63–34.20 秒 | 人物侧身打字，输入「验收通过，把这三项任务标为完成。」 | rider.py、actors.py、timing.py |
| 34.20–36 秒 | 回车发送时屏幕一闪，镜头拉远，同一条气泡回到对话区 | actors.py、sailboat.py、music.py |
| 36–40.58 秒 | 三行任务先显示等待环，再随节拍切换为已完成 | actors.py、timing.py、music.py |
| 40.58–45.58 秒 | 对话框消失，完整展示两岸夜景。六朵像素烟花随旋律绽放，湖面映出倒影 | fireworks.py、lake.py、music.py |
| 45.58–49.8 秒 | 依次展示 WorkBuddy、Codex、Cursor 和 Claude Code | film.py、portrait.py |
| 49.8–55.8 秒 | 天亮后像素再次聚成标识，展示完工全景和接入指南 | brand.py、actors.py、film.py |

## 修改内容

- `brand.py` 的 `cells()` 从原始图标和字标读取 434 个色块。`ASSEMBLY` 控制聚合时长，片尾的 `END_SPEED` 控制重现速度。片头与左上角共用 `opening_pose()`，第 2.86 秒开始移动，第 3.92 秒停稳。横版成组缩小，竖版由上下排列过渡到左右排列。移动区间可在 `FLIGHT` 中调整。
- 对话文本在 `timing.py` 的 ASK、TASKS、SOURCES 和 ANSWERS 中。ASK 和 ANSWERS 的每组两段文字对应竖版的两行，横版会拼为一行。若新增汉字，请设置 `CJK_FONT` 指向完整的思源黑体简体中文可变字体，例如 `export CJK_FONT="$HOME/Library/Fonts/SourceHanSansSC-VF.otf"`。
- `daylight.py` 的 WIDE 和 TALL 分别控制横竖画幅的太阳高度，SKY 定义晨光、正午、晚霞和暮色的渐变色。白天以浅蓝色为主，日轮大小在 sun() 中控制，warmth() 调节云层、建筑和水面的暖色。日落时，山脊和建筑会遮住日轮，水面反光随之消退。第 29.78 秒起使用原有夜景。
- `stages.py` 中的 PLANS 定义每栋建筑的施工时间与轮廓，LIGHTS 定义亮灯顺序。镜头在 `lake.py` 的 lake_camera 中，帆船运动由 TRACK 和 TRACK_TALL 控制。修改这些参数时请一并查看横竖版，检查风车叶片与船帆的遮挡关系。
- `sailboat.py` 在 256 × 176 的网格上分层绘制船帆、船身、座椅与灯。船头向右，人物坐在左侧船尾，朝右操作电脑。船身和倒影共用当前帧的画面。`rider.py` 的 AVATAR 定义人像。远景使用 PROFILE 剪影，转脸时读出头像的脸部像素。两只手交替按键，发送前抬腕。
- `timing.py` 的 CONTACT 定义风吹到帆上的时刻。第 14.56 秒，帆布鼓起，桅顶小旗向右展开。第 14.68 秒起，SURGE 控制船体加速和尾流。船帆与电脑上的标志保持正向。横竖版的航线各自配合镜头，保证从风车到展馆的航程中小船相对岸边持续向右移动。
- `timing.py` 的 PUSH、ACCEPT、SEND、PULL 控制推近、输入、发送和拉远。增加的两小节由 BRIDGE 定义。`lake_time()` 在近景放缓远处景物的变化，让后半段按原来节拍继续。`actors.py` 的 `acceptance_pose()` 控制气泡从电脑旁移动到常规位置的轨迹。
- `timing.py` 中的 `typing()` 和 `actors.py` 共用逐字显示的时间表。每个可见字符的声音随首帧响起，空格静音。手动输入和回车音效偏右，与右侧的对话头像和近景里的电脑位置对应，回复声偏左。`music.py` 中的 `keyboard()` 负责按下和回弹，`dialogue_gain()` 在对话期间稍微降低伴奏音量。
- `timing.py` 的 CHECKS 让三项任务分别在 37.8、38.4、39.0 秒完成。每行文字打完后显示 40 帧（约 0.67 秒）的像素等待环。绿色对勾、已完成文字与提示音共用时间点，最后一项完成后显示「三项任务已同步到禅道」，与「已完成」共用 `actors.py` 的 COMPLETED 绿色。提示完整显示 66 帧（1.1 秒），在 40.19 秒开始淡出。旋律接着下行，湖面和风车保持原速。
- `music.py` 的 SCORE 定义和弦、伴奏和主旋律。全曲有 23 个四拍小节，末尾留一拍收音。每行有 16 个十六分音符位置，`-` 延长前一个音，`.` 表示休止。夜景用两小节钟琴音色取代鼓点。
- `timing.py` 的 SHOW 定义每朵烟花相对于第 40.8 秒的拍数和声像。绽放时间依次为 41.4、42.0、42.6、43.8（左右两朵）和 44.4 秒。`fireworks.py` 的 WIDE、TALL 分别控制两个画幅的烟花位置，最后一朵烟花中的金色对勾呼应任务清单里的完成标记。烟花声与画面共用绽放时间。
- 片尾二维码为 [assets/art/guide.png](../assets/art/guide.png)，目标地址是 [ZenTao CLI 接入指南](https://zentao-cli.pages.dev/#agents)。修改地址时请同时替换二维码与片尾文字。

## 导出与试听

[完整渲染](../README.md#重新渲染)会将开场标题叠在建成后的全景上生成封面，并保留无声视频轨和两份 48 kHz 立体声 WAV。`instrumental.wav` 包含主旋律和过关乐句，`soundtrack.wav` 还包含打字声、风声、湖面环境声和烟花声。

只改配乐或音效时，激活虚拟环境后在仓库根目录运行以下命令即可单独生成音轨。

```sh
mkdir -p build
python3 src/music.py build/soundtrack.wav build/instrumental.wav
```

## 素材

湖景、Pixel Tao、像素字标、天空及客户端图标来自 [ZenTao CLI 的 site 目录](https://github.com/easysoft/zentao-cli/tree/main/site)，部分 SVG 已转为 PNG。原项目的许可见 [assets/art/LICENSE](../assets/art/LICENSE)。

英文字体为 [Manrope](../assets/fonts/manrope-LICENSE)。中文字体 [Lake Scene SC](../assets/fonts/lake-scene-sc-LICENSE) 是本片使用的思源黑体简体中文可变字体子集。对话里的机器人头像依据参考图绘制，采用 19 × 17 的像素网格。配色和逐格眨眼动画在 `actors.py` 的 `robot_icon()` 中。
