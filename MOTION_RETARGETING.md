# 动作提取与精细三维建模工作流 / Motion capture & detailed 3D retargeting

**状态：制作经验与后续实现合同，非当前网页的已实现功能。** 现有 C. Geesaurus Demo 仍是离线 Mock；本文记录独立三维制作实践、可复用验收和待实现模块。不得据此宣称具备自动真人动作捕捉、Blender 渲染或真实视频生成能力。

## 1. 从分镜到可测运动

- 固定素材版本、帧率、实际 PTS、裁切起止、镜头方向及参考来源；原文件只读，派生动作、模型、渲染和音轨各自独立版本。可先逐帧检查源视频，再决定是否抽帧，不能仅凭几张图片或舞蹈印象编动作。
- 多人画面必须具有独立且持续的 track ID，分别记录主体与各陪衬人物，不用一套姿态加时间偏移替代。记录关键帧和帧间运动，无观测或遮挡明确标记，不把插值当实测。
- 观测包括头/颈、肩带、肩、肘、腕、腰/骨盆、髋、膝、踝/跗关节、脚掌及落脚点。记录局部关节方向、三点夹角、躯干倾转、左右体重转移、摆动路径、起止和停顿。力度以可观测的位移、速度与加速度峰值、反向制动和动作幅度描述；单目画面不能唯一恢复三维关节角或力/力矩。
- 对低置信度帧先寻找前后可见证据并人工修标，保留原检测、补值与修正来源。用时间戳对齐关键动作与速度峰，不能把整体加速或两首不同音乐的节拍当成动作真实改变。先验证静音画面；如有授权的用户原音，另存同步审看版，不能未经授权抓取或重建音乐。

## 2. 从概念图到精细模型

- 角色概念图应包含同尺度正、背、侧、三分之四视角、无衣轮廓、衣着、关节伸屈与剧情特有动作。场景另有多角度、地图及道具接触视图。概念图本身不是三维扫描；先测比例、轮廓与标记色，记录图与图之间不一致之处。
- 改变身形必须同步重设关节、重心、骨骼长度、动作和服装；不能只拉长脖子和腿。用实际网格、蒙皮和渲染比对，而非单看生成图。头颈交界用连续曲面和真实阴影验收，不藏接缝、不做分节球柱。
- 鸟类的翼根、肘、腕、翼尖和人类手臂不一一等价。鹅翼应具自然渐缩、非等长飞羽、近翼次级羽、连续层叠覆羽；不能画成矩形、两张纸、大刀片、人类二头肌或羊毛大衣。肘腕联动、羽轴长度、局部弯扭和相邻羽片滑移由骨骼及蒙皮约束；不以羽毛随意独立扭曲补偿错误的骨架。
- 先构建无衣鸟体和合理的鸟类后肢（髋、膝、跗间关节、趾），再作服装层、红羽或其他身份特征、衣摆/羽毛随动。模型着色、碰撞和骨架分别验，不能用滤镜或挪相机掩盖穿插。非鸟类物种同样要先核其自身解剖。

### 2.1 以参考图为定装基准，从空网格重建 / Reference-first mesh reconstruction

**实物先导已完成；同角色、同标定的源码无旧网格复现已验证。新角色泛化尚待验证。** 当已有低精度模型的整体造型不对时，不再把它作为形状基准逐点迁就。批准的多视角角色设定是最终外观的目标；复用旧工程的坐标约定、可验证骨骼知识或工具链，不等于复用错误的几何。

1. **冻结参考与标注**：使用合法自备的正、侧、背、斜四格参考，记录原始尺寸、不可见处和视角不一致。自审参考是否具有正确的肢体、衣物、道具及角色身份，不合格视角不作为建模目标。按同一尺度量颅宽、脸颊、喙根/尖、眼心、后脑、颈中线、肩背、躯干宽厚、折翼轮廓及足部，提取独立的轮廓和部件掩模。不要把生图当扫描数据。
2. **重建干净的可编辑三维体**：以正面宽度、侧面纵向轮廓和后视横宽等截面建立连续体表，并用斜视检验深度和遮挡；自然协调互相冲突的视角，而不是改变局部配准把误差藏掉。分层建立连续头颈、眼眶与眼睑、喙、鸟体、具有体积的翼床、不同长度和弧度的飞羽、覆羽、足和独立衣物。服装层有袖窿、实际带路、褶皱、厚度和体表间隙。头颈羽毛方向、密度和长度应沿局部曲面逐区变化，不使用规则鱼鳞或噪声凹凸来代替羽毛结构。
3. **实际相机校准与多视图闭环**：先固定同尺度相机和姿态；原先导采用可复现的等效正交相机方位 0°、90°、180°、50°、俯角 0.072 rad，允许整幅水平平移；这些是该先导的制作假设，非所有生成图的真实相机或固定参数。每个视角实渲无凹凸灰模、正常材质及部件 ID；量全身及头喙、颈、可见翼、足的轮廓 IoU、双向最近边距均值/P95 和关键点像素误差。相机不匹配或不可见区域明确记录。全身 IoU 高不代表眼神、羽缘或内翼的体积正确，必须独立看特征区和局部高清原图。
4. **保留反例而非单指标选版**：真实白鹅先导四视全身 IoU 为 .951/.942/.949/.860，但前斜视头喙仅 .738、可见翼 .671、足 .587，尚不能认为完整定装结束。另一套重建令斜视翼区由 .669 到 .711，却令背面 .701 降到 .617，因此被撤回。保存两种几何、固定相机和指标；颜色修正与几何修正分开验证。不要用全局平均分掩盖单部位失败。
5. **接触独立验收，再绑定动作**：实物先导在每侧翼内面各抽 481 个固定网格点，衣面最近距离中位数约 10 降至 1.19 模型毫米；首次贴近造成 1,035 对相交三角形，局部退让后重开工程验证静态翼衣、翼身未检出交面。距离抽样不能证明整翼贴合，静态零交面也不能证明动态无穿模。下一道独立门是衣物沿压力方向有限压下、侧向让开、回弹、翼根和羽层在原动作中的连续接触，不靠整体移翼、缩羽或删除快速动作规避。
6. **同机位材质与真实模型保存**：交可编辑网格、建模源码/参数、参考图校验值（私有记录）、相机矩阵、分区掩模、逐角原渲、指标、失败变体及软件版本。先小分辨率短转台，再同机位高清静帧；转台只说明静模从多角度可见，不是动画验收。只有静模达到观感与解剖评审、随后动作/衣物/支撑/时序均通过，才扩展连续动画。原文件、旧模型和候选各自保留。

**可复用交付合同：** 给下一执行者同一合法参考、参数化建模程序与部件掩模、可核验输出和失败案例，不仅给自然语言提示词或最终 .blend。独立执行者应在干净目录从参考与代码重建而非直接打开旧成品；保存命令、依赖版本、输出哈希和同角度实际渲染。只有真复现才宣称更换执行模型依然达到质量基准。当前已有较接近参考的可编辑静模；由 6.2 Astra Ultra 在独立干净目录仅使用原参考图、已有手工校准的参数和源码重新构建，无旧 .blend 作为输入。Blender 4.3.2 CPU Cycles 实测四视实色、灰模、部件图共 12 张，1254×1254 解码 RGBA 逐像素与原先导相同；求值网格 1,262,384 顶点和 2,264,162 三角的坐标与索引哈希一致，32 行分区指标及静态接触报告一致。不宣称 PNG 文件字节完全相同，也不宣称任意新参考图自动重建。原截面、眼喙及羽列仍需要针对各人设独立标定；可公开的参数化泛化测试另外验收。通用方法、无私有素材的实现和合成测试可以公开；原角色图、视频、工程和识别数据不随本文发布。

**公开可执行组件：** [`tools/reference_model_qa/`](tools/reference_model_qa/) 包含 RGBA 视角比较、连续比例变形和两套可执行合成测试。独立复现工作另从空场景生成一个短颈、圆颊的合成实验变体，冠顶四视下降 30 px，正脸宽 65→79 px，衣领以下四视 IoU 1.000，静态翼衣/翼身未检出交面，网格哈希不同。这只验证在已标定程序中改变几何参数有效且未扰动受保护区域，不是对未见新角色的完整参考拟合，也不替换获认可原模型。

English: Treat approved multi-view design images as appearance targets, not scans or incremental constraints from a rejected low-detail mesh. Reconstruct an editable continuous body from aligned sections, then separately create facial features, volumetric wings/feathers, feet, clothing and attachments. Render matched neutral clay, shaded and part-ID views; inspect per-feature IoU, boundary distances and landmarks, as well as close-up appearance. Preserve rejected variations and distinguish static contact from dynamic pressure/recovery. Validate the reproducible reference-to-mesh build in a clean environment before claiming portability across AI models. This is an independently reproducible-workflow target grounded in a real static pilot, not a claim of generalization to a new character or full animation. A clean source-only rebuild of the same calibrated subject by an independent 6.2 Astra Ultra worker reproduced all 12 decoded views and evaluated mesh hashes exactly; the calibrated subject-specific inputs are still necessary.

## 3. 动作重定向与约束

保持动作语义、节奏与视觉力度，不移植人体数值关节角硬套到动物。用局部坐标系、目标骨架关节限制、逆运动学、足底接触、重心转移、低置信度动作标记和相邻帧连续性重定向；三角色分别求解。用正侧背固定视角和最终摄影机对照。对于不可实现的人类姿态，采用同语义的动物改编而非强扭超过解剖范围。

鸟翼参考研究的适用范围要分清：Harvey et al. (2022), *Birds can transition between stable and unstable states via wing morphing*, Nature 603, 648–653, [DOI](https://doi.org/10.1038/s41586-022-04477-8), [开放原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942853/)，[作者数据](https://github.com/charvey23/AvInertia)。研究包括加拿大鹅翼关节被动活动范围；需实读定义与对应物种数据后才可定量用于本项目，不能把被动运动范围当成主动舞蹈的常态。当引用研究中的羽毛或关节数据时，在实际验收报告和必要的片尾声明中标明真正实施的约束及来源；未用数据不能声称已通过。

### 3.1 关键动作的多视角生图与实模闭环

生图与三维渲染是两种不同的证据。先把连续表演拆成有意义的关键动作及过渡（例如接物、转身、起身、目光转移、情绪反应），不需要每一帧都生成图片。

1. **候选人设与分镜**：先定人物身份、身体比例、服装和场景，生写实的正、侧、背、斜视参考；对多人场景记录每位角色自己的动作及反应，不只记录主角。不使用未获授权的私有原片、音频或可识别素材作为公开示例。
2. **关键姿态参考**：针对每个动作生同一人设、同一姿态的多视角参考，记录动作意图、支撑足、头颈与翼的位置、遮挡及道具接触。生成彼此矛盾的视角必须标明或重做，不能把生成的背面当成真实单目影像测得的背面。
3. **实际同姿渲染**：使用同一个可编辑三维模型，在每个对应视角设置匹配的相机、尺度、姿态和光照；逐角并排比较生成参考与真实模型渲染。角色轮廓、羽毛层次、关节走向、接触位置、表情与可辨认的动作方向应分别验收。不要镜像、换机位、用滤镜或裁切来掩盖模型问题，也不要用生成图代替实渲。
4. **连续动作验收**：参考图只负责关键姿态的方向和审美；关键动作之间仍落实连续轨迹、真实快动作与检测异常区分、速度和节奏、支撑/道具接触、几何穿插、逐帧身份核对。最终以可编辑源、实际连续渲染及正常速度和半速回放为依据。单一关键帧或几张生成图不是整段动画通过的证据。

**逐角色像素级形状验收（新增要求，待实际批量验证）**：同一人设的每个角色、每个关键姿态分别输出无损高分辨率实渲和参考对照，不只挑主角。校准相机、姿态、尺度和可见标记后叠加轮廓蒙版；记录 silhouette IoU、边缘距离（像素及身长归一）、头颈中线、颈背曲率、关键比例及遮挡差异。明确分辨率、对齐基准和允许的刚性/尺度变换，不以非刚性变形参考或目标来消除真实偏差。颜色和纹理差异受生成参考、光线、遮挡及材质影响，需要分别诊断；像素差不等同模型错误，生成图也不是真实三维扫描。把同机位未压缩实渲与编码后的解码帧比较，分离网格/蒙皮/羽毛造型问题、灯光采样及视频缩放压缩；放大图像不是增加模型细节。保留每位角色的前后叠图、量化结果和未过项目，不能用单个代表角色或漂亮视角替代全部验收。

For each character, align matched rendered/reference views and overlay silhouettes; report IoU, boundary distances in pixels and normalized units, neck/back shape and landmark proportions. Compare lossless stills with decoded video to separate asset quality from compression, lighting and sampling. Do not use nonrigid alignment to hide mesh errors or assume generated pixels are ground truth.

### 3.2 解剖约束与观看感受的双重验收

- **不要照搬厘米**：人体的 5 cm 肩位移与鹅体的 5 cm 并不必然具有相同视觉强度。源与目标各自以稳定的身体、头部或肢体尺度归一，比较相对位移、局部角度、画面轮廓变化、速度峰和动作时序；显式标注使用的尺度、投影相机与遮挡范围。
- 先以物种实际的肩、肘、腕、颈、髋、膝、跗关节及足趾可动范围作为硬约束，再以语义、观看力度及节奏为软目标。若单一翼关节在合理范围内仍显幅度不足，允许由颈部转动、躯干倾斜、足步、重心和翼的组合补足；不要拉长羽轴、增设人类肱二头肌或将翅膀变成手臂。应同时检查幅度过大和不足，不能一律增幅。
- 人的眼神、面部表情与手势应转为动物可读的眼睑、凝视、嘴喙、颈部、翼和重心组合。表演人物的听、看、等待、迟疑、接话等也需独立处理。保留动作功能而非复制人类面部器官。
- 道具动作要验证实际接触、支撑和放开，避免只有接近的静态外观。多角色或机位切换时独立确认身份；检测置信度高不保证关节属于正确人物。

### 3.3 真实绑定表优先于推测的层级规则

在实际独立转接试验中，按羽毛层号统一绑定近翼会把原模型的胸部肩底羽错误地带随翅膀，导致衣物穿插。先用原模型的逐羽父级与权重核对，再用同一姿势、同一机位及精确三角面相交检查定位。局部硬抬羽片虽可能避开衣物，却可能引入邻羽的新穿插；优先恢复正确父级，并保留真正正常的覆盖、叠片和贴近接触。试验已见纠正父级后局部真实相交消失，但这是特定羽根及特定运动的结果，不能宣称整只动物、所有动作和所有衣服都已无穿模。后续模型须按自己的真实绑定数据复核，不宜无差别套补丁。

### 3.4 从带噪动捕观测拟合人体动作，再重定向 / Fit latent human motion before retargeting

**新增实施方向，待真实连续片段验证。** 逐帧动捕的关键点和关节角是带噪的观测，不应直接作为目标动物骨架的驱动命令。与根据观测信号拟合可控合成系统的思路相似，应先在人体运动模型中求一条能解释原片、人体实际可做且时间上连续的动作轨迹，再将其转译为目标物种的动作。

1. **区分观测与状态**：保留每一帧的原始关键点、检测置信度、人物归属、相机/镜头切换、实际采样时间和遮挡状态；把骨架关节角、躯干姿态、骨盆、脚底接触等作为待估状态。遮挡、镜头改变和误跟人物不能被当作关节的真实急动。单目观测不足以唯一恢复深度、关节力矩或真实肌肉力，推测项单独标明。
2. **拟合可信人体运动**：固定各身体段长度和合理的个体尺度，使用人体关节活动范围及关节间联动、连续的运动速度/加速度、支撑/落脚/道具接触与原片可见动作节奏作为约束。可用加权重投影误差或观测误差加速度、加速度变化等平滑正则，以及真实关键动作和相位锚点构成优化目标。根据实际置信度和观测覆盖调整各项权重；角度采用连续或适当的旋转表示。不能因为一条运动曲线更平滑，就认定它比原片更忠实；不同镜头或有真实冲击的动作边界需分别处理。
3. **低通是诊断和对照，不是最终答案**：在实际采样率下分别保留未经滤波的原始观测、适当低通处理（离线可选零相位，记录截止频率、阶数及边界处理），以及受人体运动约束的拟合结果。对比原片可辨认的急动、甩头、屈膝、骨盆起落、转身、抬手、接物等；不要用单一截止频率消除所有高频变化。检测点的不规则往返抖动、孤立跳帧与真实灵巧动作应按原片证据区分。低置信或完全遮挡处可用模型推断，但须标注不确定性，不能宣称测得。
4. **转译全身协调，不孤立驱动肢体**：凝视、头部、颈部、胸与骨盆应随原动作的重心、屈膝和节奏协同变化。原动作的身体起伏往往比末端手势更能决定观感；将拟合的动作语义映射到动物时仍需满足目标物种的活动范围、足底支撑、合理躯干和翼配合。颈部等多关节链还应检查实际皮肤/羽毛网格的连续切线和曲率，避免每个骨点都出现一截突兀折角。道具及服装接触需独立验。
5. **三臂验收**：把同一真实片段的原始观测驱动、低通驱动和约束拟合驱动分别渲染到同一角色、相机、尺度和时间轴，附同步原片。量化观测可见处误差、抖动或无依据的高频往返、动作峰值与发生时刻、关键接触时刻、运动幅度、骨长和关节范围，以及真实模型穿插。正常速度和慢速同时看，尤其检查合理的快动作是否被滤掉。只有更少的非真实颤抖、关键动作与节奏仍在、目标模型约束均通过，才能采纳对应方法。按人、关节、镜头列原测、拟合与缺测覆盖；保存原始轨迹、处理参数、拟合状态、渲染与回退版本。拟合结果不能反过来冒充原始真值。

English: Treat pose-estimator output as noisy observations, not direct animation commands. Fit a latent human-motion trajectory with calibrated segment lengths, human joint limits, temporal dynamics, observed rhythm/key events and contact constraints; then retarget it to the animal's anatomy. Confidence-weighted observation or reprojection errors and appropriate smoothness penalties are candidate terms, not a verified algorithm here. Compare unfiltered observations, low-pass filtering and constrained fitting on the same real clip. Report actual sampling, parameters, jitter reduction, source-visible motion amplitude/timing, contact and continuous mesh checks. Preserve plausible fast motion and flag occlusion uncertainty rather than smoothing indiscriminately. Do not conflate inferred monocular depth or forces with measured quantities. Evaluate coupled head, torso, pelvis and knee motion, not just end-effector targets. This section is a prospective implementation and acceptance contract; no accuracy or completed automated fitting capability is asserted.

#### 相关既有研究（方法参考，尚非本项目已采用实现）

- Gleicher (1998), [Retargeting Motion to New Characters](https://graphics.cs.wisc.edu/Papers/1998/Gle98/)：以时空约束求解动作转接，保原动作频率特征；原主要对象是同骨架结构、不同肢段长度的角色，不能直接保证人到鸟成立。
- Akhter & Black (CVPR 2015), [Pose-Conditioned Joint Angle Limits for 3D Human Pose Reconstruction](https://www.cv-foundation.org/openaccess/content_cvpr_2015/html/Akhter_Pose-Conditioned_Joint_Angle_2015_CVPR_paper.html)：以动捕数据建立姿态依赖的关节活动范围模型，说明关节范围不应只按独立恒定角度截断；仍须核特定人体及目标动作的适用性。
- Shimada et al. (SIGGRAPH Asia 2020), [PhysCap](https://vcai.mpi-inf.mpg.de/projects/PhysCap/)：单目观测、时空一致的逆运动学和物理优化结合，考虑脚地接触、重力与生物力学合理性；其单人假设、跟踪和环境条件不一定适用于多人遮挡舞台。
- Rempe et al. (ICCV 2021), [HuMoR](https://geometry.stanford.edu/projects/humor/)，[原论文方法](https://openaccess.thecvf.com/content/ICCV2021/papers/Rempe_HuMoR_3D_Human_Motion_Model_for_Robust_Pose_Estimation_ICCV_2021_paper.pdf)，[补充 §8–9](https://geometry.stanford.edu/projects/humor/supp.html)：从带噪、部分可见观测拟合人体运动先验与接触；补充展示复杂舞蹈、高加速度及窗口接续，也展示严重遮挡和错检失败。此为潜在人体动作拟合最直接的参照；不将其学习先验称为完整生物力学真值。
- Zeng et al. (ECCV 2022), [SmoothNet](https://github.com/cure-lab/SmoothNet)：学习单关节的长程时间关系以改善姿态估计的颤抖，为时序去噪基线；不等同于人体关节范围或地面接触的硬约束。
- Casiez, Roussel & Vogel (CHI 2012), [1€ Filter](https://gery.casiez.net/1euro/)：根据运动速度调节低通截止频率，权衡抖动和滞后；实时滤波基准，不能以高速度直接判断某帧一定真实，亦不能替代离线约束拟合。

以上为已查作者/会议原始资料。当前不声称已经运行这些外部模型、不引用其精度作为本项目结果；如后续实际采用，另记版本、许可、参数与实测对照。 

## 4. 可检验交付合同

每条镜头建议保存：
```json
{"shot_id":"fictional-shot-001","source":{"sha256":"<source hash>","timebase":"<actual PTS>","start_s":0,"end_s":6},"characters":[{"track_id":"lead","rig_version":"<pinned version>","annotations":"<versioned joint observations>","contacts":"<foot/object contact intervals>","retarget":"<mapping and constraints>"}],"render":{"variant":"pilot","fps":30,"width":1080,"height":1920,"audio_mode":"silent"},"qa":{"decode":"pending","motion_match":"pending","silhouette":"pending","collision":"pending","human_review":"pending"}}
```
这是 JSON 合同示例，无真实素材、账号或声音。

验收闸门：先同机位同光照前后对照、关键帧/正常速度/半速连播；逐帧核观察与补值、脚底位置、羽缘剪影、肩翼折角、脸部遮挡、衣服穿插、各角色节奏；再检查镜头推拉/扫光、亮度、观感与观众重点。完整成片须核真实解码帧数、时长、音轨策略及可编辑源/版本回执。局部真实先导通过不代表全片、真实设备或生物力学模型全部通过。

### 实践结果与剩余风险

独立三鹅项目已实际输出高精竖屏无声样片及全段 26.4 s、30 fps / 792 不同解码帧；版本迭代曾改善肩羽穿插、横挡和遮脸，并保留动态运镜/扫光。此前对照测出局部羽片仍偏厚、近肩覆羽穿插、部分动作像人类臂展过大和羽缘像硬片；因此须保留这些失败样本，下一轮分别验证翼关节局部修正与全身鹅式重定向。不将本经验等同于已完成通用自动化模块，不保证每个角色的所有关节已通过。新的多人动作提取仍在独立先导验证，待真实交付再更新本文件。

## English summary

The workflow is a design contract, not an implemented feature of the current demo. Pin source video, PTS, character identities, asset versions and permissions; track each performer independently, with visible/inferred/missing observations, foot contacts, joint trajectories, velocity/acceleration peaks and timing. Monocular footage cannot uniquely recover 3D pose or force. Rebuild anatomical proportions and joints rather than stretching a mesh; retarget motion semantics using species-appropriate limits, IK, body-weight transfer and feather/cloth deformation. Separate visual approval, geometric collisions, anatomically plausible motion, temporal fidelity, camera and lighting. Generate multi-view design references per meaningful key action, then compare real renders of the same editable model in matching views; keep generative references separate from measurements. Evaluate anatomically plausible motion and perceived amplitude separately using body-normalized displacement, projected silhouette and timing; compensate through coordinated neck, trunk, footwork, weight shift and wing motion rather than copying human centimetres. Treat detected human poses as noisy observations; compare raw, low-pass, and anatomically and temporally constrained latent-human-motion fits before animal retargeting, measuring preservation of genuinely fast actions and whole-body coordination. Inspect actual feather-parent bindings and exact contact geometry. Use same-camera comparisons and complete decode checks. Keep short verified pilots and edit-ready assets, distinguish real measurements from assumptions, cite only research actually applied, and preserve originals. Private media, personal records and credentials must not be committed to the public repository.
