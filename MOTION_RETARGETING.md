# 参考驱动的精细三维建模、动作与验收
Reference-driven modeling, motion reconstruction and retargeting

**范围与状态：** 这是独立三维制作的实践手册与实现合同。C. Geesaurus 当前网页仍是离线 Mock；不据本文宣称自动动捕、三维生成或 Blender 渲染服务已集成。私有原片、角色图、工程、个人信息和凭证不公开。新增经验优先归入以下对应章节，而非不断追加零散日志。

## 1. 总体流程：先定装，再绑定，再验全片

|阶段|主要输出|进入下一阶段的条件|
|---|---|---|
|素材与设计|原素材时间轴、分镜、逐角色多视角设定、关键姿势、场景和道具图|素材合法可用；人物形态、服装、关键动作、镜头不自相矛盾|
|参考驱动建模|真实可编辑网格、拓扑、骨架、羽衣层、场地和道具|同尺度多视角实渲与参考在整体和局部上都接近；无明显静态穿模|
|人体运动恢复|原观测、低通对照、受人体约束的状态拟合、遮挡标记|源片真实急动、全身节奏、接触和身份在证据范围内得到保留|
|物种重定向|各角色的骨骼及全身轨迹、衣物和道具接触|物种实际活动范围、相对幅度、语义与节奏、支撑相符|
|短片到全片|关键动作/转台、同机位先导、全片和复现包|逐帧检查、运动观感、音画同步、可恢复性均核实|

角色、场景及道具使用相同的参考—实体—多角度实渲验收原则。不要把好看的生成图、动捕表、静态转台、少数漂亮帧或低码率样片当成已通过全片。

## 2. 建模：由批准的参考图重建，不迁就失败网格

### 2.1 设计、视角与三维几何
- 先生成或取得健康、合法自备的同尺度正、背、侧、斜视概念图，无衣轮廓、衣着、关节伸屈和关键表演姿势；场景另备地图、多角度和道具接触视图。逐角色确认身份、肢体数量、羽翼、道具及服装无畸形（例如背包确实在背后）。多角度生成图不是扫描或实测隐藏面；矛盾处标明或重做。
- 固定参考版本，量颅宽、脸颊、喙根和尖、眼心、后脑、颈中线、肩背、躯干横纵厚度、折翼和足。原体形明显失败时重新建立连续三维截面，而非修旧网格的几个参数。融合正侧背截面，斜视检验体积、遮挡与深度。变化身形时同时重设骨骼长度、关节位置、重心和衣物。
- 按真实结构分层建立头颈连续曲面、眼眶眼睑、喙、躯干、具有体积的翼床及逐羽根、足和独立衣物。避免球柱拼接、颈分节、头顶规则刮痕、硬纸翼及人类二头肌。羽毛方向、长度、曲率及密度须沿局部曲面变化，不能用纹理或噪声遮掩结构。
- 翼有肩肘腕、渐缩、非等长飞羽、内翼次级羽和连续多层覆羽；真实羽轴弧长及局部弯扭、相邻羽列滑移应合理。模型姿态与鸟类后肢（髋、膝、跗、趾）协调，衣物有袖窿、厚度、接触、褶皱与真实带路，场景实体同样必须真正建模，不能只用贴板。

### 2.2 同机位逐部位测量与视觉闭环
1. 固定相机、尺度、姿态及光线，原渲灰模、材质实色、部件 ID，输出每个角色、每个重要姿态的正侧背斜高清对照。明确相机假设、参考矛盾、可见和不可见区域；只用刚性/尺度配准，不非刚性变形图像以掩盖偏差。某先导相机为等效正交、方位0°/90°/180°/50°、俯角0.072 rad，仅是该先导的校准假设。
2. 记录全身和头喙、颈、翼、足的 silhouette IoU、双向边缘距离均值/P95（像素及身长归一）、关键点误差、颈背曲率及遮挡。所有特征区都看真实局部高清图，不以全局平均替代；颜色与光照和几何独立检验。比较未压缩静帧和解码帧，区分几何精度、蒙皮、灯光采样与视频编码。
3. 新候选改善一个视角而显著损害另一视角、出现畸形或漏翼时撤回并保存反例；不能靠缩羽、挪相机、裁切、换机位或滤镜。保留设置、失败变体、实际模型、真实相机及复现数据。
4. 静态形状过关才进入关键动作；短转台只证明真实静模多角度可见。翼贴衣时不仅要无交面，还要接触间隙、衣物压下、侧向让开和回弹合理，之后以动态验证。不能用静态零交面推断整片不穿模。

## 3. 动作：先恢复可信的人体运动，再转译为动物

### 3.1 源观测与关键动作
- 固定授权源片、实际帧率/PTS、镜头、起止和素材版本；保留原始关键点、各人持续轨迹 ID、置信度、遮挡和缺测。不要用同一姿态加时间偏移替代多人；遮挡处结合前后可见动作反推，明确标注推测、插值、观测。
- 按实际动作相位标记头/颈、肩肘腕、胸与骨盆、髋膝踝、脚掌/支撑、目光和表情、道具接触，记录位移、速度、加速度峰、反向制动和停顿。只从实际画面可见量讨论运动效果；单目无法唯一估计三维、力矩或肌力。
- 对有意义的动作及过渡生成多视角目标姿势（非逐帧生图替代运动），审支持足、视线、翼的方向、幅度和接触。生成视角仅作为审美/姿态参照，不冒充源片真值。多人场景还要有其他人的听、看、等待、迟疑与反应。

### 3.2 降噪不等于抹平真实的快动作
目前为待验证的通用实现路线。把估计器的关节作为观测而非直接动画驱动。先固定个体尺度和身体段长度，以关节活动范围及姿态相关约束、地面/道具接触、时序连续性、实际视频证据共同拟合潜在人类运动。候选目标可包含置信度加权重投影误差、速度/加速度平滑惩罚和关键相位锚定；旋转使用连续或合适表示，切镜、冲击和遮挡分开处理。

**三路同源验收：** 原始驱动、记录实际采样率和截止频率/阶数/边界处理的低通（离线可用零相位）、人体约束拟合三种，在同一模型、相机和时间轴上并列。对比真实急动、头转、躯干起伏、屈膝、接物、速度峰和接触时刻；去除无依据抖动而保留灵巧动作。正常速度、半速和关键源帧共同检查。质量报告列误差、缺测覆盖、标注与拟合状态。未运行真实验证前不报告自动拟合精度。

### 3.3 目标物种、动态接触与观感
- 不复制人体厘米或关节角。按稳定身体、头部或肢段尺度归一相对位移、局部角度、投影轮廓和速度；明确相机与遮挡。先守物种解剖约束，再以动作语义、观感力度与节奏为软目标，利用颈、躯干、足步、重心与翼协同补足幅度，而非拉羽或造人类臂。颈部皮肤与羽毛须连续切线、曲率。
- 保持身体段长度，肩肘腕联动、逆运动学、物种关节范围、脚底支撑和重量转移。道具接触、放开与惯性、衣物压缩及回弹单独检查；必须逐角色保真实表演的节奏。表情用眼睑、凝视、嘴喙、颈、翼、重心表达，而非复制人类五官。
- 先查实际绑定/逐羽父级及蒙皮，而非按层号推测。胸肩底羽误跟翼会产生穿插；硬抬某根羽可造成邻羽碰撞。处理应区分必要羽根嵌入、正常覆盖滑移和真正可见穿模。优先正确蒙皮及衣物局部形变，不整体挪翼、不缩羽、不删除动作。
- 全帧核交面、翼轴长度、关节活动、足漂移、角色遮挡与出框。少数姿态抽检可用于快速迭代，但不能证明整段合格。被动关节活动范围不是真实主动舞蹈的充分条件。

## 4. 摄影、产出与复现

**分层验收**：先锁同机位与光照诊断几何，再验证摄影、远景、特写、可见性、观众注意与画面过渡。将出框、自己衣物遮挡、其他人物遮挡分开量；不能拿一次露脸掩盖另一演员。实际解码独立帧、帧率、时长、源片 PTS 对齐都要核。源音轨仅在用户提供且允许编辑时保留另存同步版；不得外取或重建保护音乐。静音测试与有声审看各有独立证据。

每镜头保存原素材校验、版本、建模及动作源码、相机、分区掩模、逐角原渲、参数、依赖和可恢复工程。原始文件只读、保留失败和前版；重开实际工程而非只检查脚本。全片前可先批量小分辨率先导，按可恢复短批渲染，最后核独立解码帧和输出，禁止把未保存的中间过程视为已完成。

### 4.1 交付合同（合成示例）
```json
{"shot_id":"fictional-shot-001","source":{"sha256":"<source hash>","timebase":"<actual PTS>","start_s":0,"end_s":6},"characters":[{"track_id":"lead","rig_version":"<pinned version>","annotations":"<versioned joint observations>","contacts":"<foot/object contact intervals>","retarget":"<mapping and constraints>"}],"render":{"variant":"pilot","fps":30,"width":1080,"height":1920,"audio_mode":"silent"},"qa":{"decode":"pending","motion_match":"pending","silhouette":"pending","collision":"pending","human_review":"pending"}}
```

无真实素材、声音或个人信息。逐镜保模型、动作、接触、镜头、帧轴及验收版本，未通过项明确列出。

## 5. 研究依据与使用边界
### 5.1 鸟类形态和关节
Harvey et al. (2022), *Birds can transition between stable and unstable states via wing morphing*, Nature 603, 648–653, [DOI](https://doi.org/10.1038/s41586-022-04477-8), [开放原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942853/), [作者数据](https://github.com/charvey23/AvInertia)。数据包含加拿大鹅的被动翼关节范围；须使用对应物种和原论文三点角度定义。被动范围不保证主动动作或观感。实际应用才写入项目报告、必要时片尾，不以引用代替实测。

### 5.2 人体动作拟合与重定向研究

- Gleicher (1998), [Retargeting Motion to New Characters](https://graphics.cs.wisc.edu/Papers/1998/Gle98/)：以时空约束求解动作转接，保原动作频率特征；原主要对象是同骨架结构、不同肢段长度的角色，不能直接保证人到鸟成立。
- Akhter & Black (CVPR 2015), [Pose-Conditioned Joint Angle Limits for 3D Human Pose Reconstruction](https://www.cv-foundation.org/openaccess/content_cvpr_2015/html/Akhter_Pose-Conditioned_Joint_Angle_2015_CVPR_paper.html)：以动捕数据建立姿态依赖的关节活动范围模型，说明关节范围不应只按独立恒定角度截断；仍须核特定人体及目标动作的适用性。
- Shimada et al. (SIGGRAPH Asia 2020), [PhysCap](https://vcai.mpi-inf.mpg.de/projects/PhysCap/)：单目观测、时空一致的逆运动学和物理优化结合，考虑脚地接触、重力与生物力学合理性；其单人假设、跟踪和环境条件不一定适用于多人遮挡舞台。
- Rempe et al. (ICCV 2021), [HuMoR](https://geometry.stanford.edu/projects/humor/)，[原论文方法](https://openaccess.thecvf.com/content/ICCV2021/papers/Rempe_HuMoR_3D_Human_Motion_Model_for_Robust_Pose_Estimation_ICCV_2021_paper.pdf)，[补充 §8–9](https://geometry.stanford.edu/projects/humor/supp.html)：从带噪、部分可见观测拟合人体运动先验与接触；补充展示复杂舞蹈、高加速度及窗口接续，也展示严重遮挡和错检失败。此为潜在人体动作拟合最直接的参照；不将其学习先验称为完整生物力学真值。
- Zeng et al. (ECCV 2022), [SmoothNet](https://github.com/cure-lab/SmoothNet)：学习单关节的长程时间关系以改善姿态估计的颤抖，为时序去噪基线；不等同于人体关节范围或地面接触的硬约束。
- Casiez, Roussel & Vogel (CHI 2012), [1€ Filter](https://gery.casiez.net/1euro/)：根据运动速度调节低通截止频率，权衡抖动和滞后；实时滤波基准，不能以高速度直接判断某帧一定真实，亦不能替代离线约束拟合。

以上为已查作者/会议原始资料。当前不声称已经运行这些外部模型、不引用其精度作为本项目结果；如后续实际采用，另记版本、许可、参数与实测对照。

## 6. 经验、验证等级与当前能力边界

真实项目已经制作并验收过 26.4 s、30 fps、792 个独立解码帧的无声版本，以及新的独立静模和短运动先导。旧版即使通过若干几何数值仍被指出羽翼如刀片、头颈或服装不自然，故后续按本手册分部诊断。下列数值为特定先导，不是通用性能保证。

- 某白鹅静模四视全身 IoU .951/.942/.949/.860；前斜头喙 .738、可见翼 .671、足 .587，整体尚不代表定装完成。另一改版斜翼 .669→.711 却背翼 .701→.617，已撤回。每侧各481个翼内面抽样的翼衣中位间距10→1.19模型毫米，首次贴近产生1,035对相交三角；局部退让后重新打开工程静态翼衣/翼身未检出相交。动态压力、回弹和全翼距离仍需验证。
- 实际改动曾暴露已固定骨长但渲染层羽轴被拉五倍、抽查未发现全片碰撞、低频采样丢失真快动作、只看主角致其他角色变差。对应的处理是定位几何层级、全帧接触检测、回到原视频逐帧、各角色多角度独立复审，而非追求数值好看。

### 6.1 三个不同的可复现性证据等级
|等级|实验|当前证据与限制|
|---|---|---|
|A 同源代码重跑|干净目录用原标定参数、原源码，不直接打开成品网格|6.2 Astra Ultra 用 Blender 4.3.2 CPU Cycles 重建同角色，12张1254×1254解码RGBA逐像素一致，求值网格1,262,384顶点/2,264,162三角形的坐标与索引哈希一致，32行分区指标及静态接触一致。**不是独立建模能力证明。**|
|B 参数泛化|已有程序改变指定几何，核不同网格和保护区域|合成短颈圆颊变体冠顶四视下降30px，正脸宽65→79px，衣领以下四视 IoU 1.000，静态翼衣/翼身未检出交面。验证有限可控参数，不证明未见角色的完整拟合。|
|C 独立参考重建|隔离执行者仅取得合法原参考、通用验收和方法，不给原角色源码、网格、标定数值、目标实渲；独立写新几何、冻结后盲比认可基准|新角色独立试验已真实生成新网格、五轮改进；四视全身 IoU .868/.748/.815/.707，局部斜头 .465、侧翼 .416；肩根、翼体积、脸和足未通过。另一次隔离同参考从零建模尚在测试。不能称已达到认可基准。|

公开通用可执行组件：[tools/reference_model_qa/](tools/reference_model_qa/)（RGBA视角对照、连续比例变形及合成测试）。当使用其他模型独立重建时，应从同一批准参考开始，保留自行编写的代码、网格、相机、各视角实渲、部位指标和失败证据，冻结候选后由独立评估者判定。只有 C 级实证通过才称方法已能脱离原人工标定泛化。不要把旧代码重跑、纯静模或技术通过混作独立艺术建模和全片通过。

## English summary
Use healthy approved multi-view references for each character, scene and prop. Build continuous editable geometry, volumetric feathers and independent clothing rather than stretching rejected meshes. Compare locked-camera clay/shaded/ID renders per feature and view. Treat pose detections as noisy observations: compare raw, low-pass and anatomically constrained human-state fits before species retargeting. Preserve real fast movements, coupled head/trunk/pelvis and footwork, and infer occluded motion only with stated uncertainty. Constrain anatomy and contact while matching perceived motion in normalized body units. Separate static and dynamic contact, visual quality and geometric metrics, camera/lighting and compression. Verify real decoded frames, timing and reproducibility, and keep failures. Source-code replay, parameter variation and blind reference-only reconstruction are distinct evidence tiers; a genuine cross-model independently rebuilt quality match is not yet established. This is a workflow contract, not an implemented automatic pipeline.
