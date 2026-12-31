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

## 3. 动作重定向与约束

保持动作语义、节奏与视觉力度，不移植人体数值关节角硬套到动物。用局部坐标系、目标骨架关节限制、逆运动学、足底接触、重心转移、低置信度动作标记和相邻帧连续性重定向；三角色分别求解。用正侧背固定视角和最终摄影机对照。对于不可实现的人类姿态，采用同语义的动物改编而非强扭超过解剖范围。

鸟翼参考研究的适用范围要分清：Harvey et al. (2022), *Birds can transition between stable and unstable states via wing morphing*, Nature 603, 648–653, [DOI](https://doi.org/10.1038/s41586-022-04477-8), [开放原文](https://pmc.ncbi.nlm.nih.gov/articles/PMC8942853/)，[作者数据](https://github.com/charvey23/AvInertia)。研究包括加拿大鹅翼关节被动活动范围；需实读定义与对应物种数据后才可定量用于本项目，不能把被动运动范围当成主动舞蹈的常态。当引用研究中的羽毛或关节数据时，在实际验收报告和必要的片尾声明中标明真正实施的约束及来源；未用数据不能声称已通过。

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

The workflow is a design contract, not an implemented feature of the current demo. Pin source video, PTS, character identities, asset versions and permissions; track each performer independently, with visible/inferred/missing observations, foot contacts, joint trajectories, velocity/acceleration peaks and timing. Monocular footage cannot uniquely recover 3D pose or force. Rebuild anatomical proportions and joints rather than stretching a mesh; retarget motion semantics using species-appropriate limits, IK, body-weight transfer and feather/cloth deformation. Separate visual approval, geometric collisions, anatomically plausible motion, temporal fidelity, camera and lighting. Use same-camera comparisons and complete decode checks. Keep short verified pilots and edit-ready assets, distinguish real measurements from assumptions, cite only research actually applied, and preserve originals. Private media, personal records and credentials must not be committed to the public repository.
