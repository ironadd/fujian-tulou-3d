# 禾安楼  /  He’an Lou

## 福建圆形土楼建筑场景 · 1.0

**[在线游览 · Live tour ↗](https://ironadd.github.io/fujian-tulou-3d/)**　·　[模型下载 · Blender + FBX + GLB](https://github.com/ironadd/fujian-tulou-3d/releases/tag/v1.0.0)　·　[山河入境 · Explore China in 3D](https://ironadd.github.io/)

围绕祖堂和石井建起四层圆楼，提供 Blender、FBX、三级 GLB 和贴图。<br>
Orbit a four-storey circular tulou and look into the courtyard at its ancestral hall and well. The model pack includes editable Blender geometry, FBX, three GLB levels of detail, textures and renders.

[![禾安楼鸟瞰](Gallery/Day_01_Hean.png)](https://ironadd.github.io/fujian-tulou-3d/)

[MIT 许可证](LICENSE)

| 白天的院落 | 傍晚的院落 |
| --- | --- |
| ![白天](Gallery/Day_02_Courtyard.png) | ![傍晚](Gallery/Dusk_02_Courtyard.png) |

本项目原创模型、材质贴图、渲染图、生成脚本和预览器按 MIT 许可发布。再分发时请保留版权及许可声明。Three.js 等第三方依赖沿用各自的许可证。

下载发行包后解压，即可按照下方说明打开模型。Git 仓库保留建模脚本及轻量网页预览，完整资产在 Releases 中。

一座原创的四层圆楼，围绕中央祖堂、石井和两座树池展开。设计参考福建客家土楼的建筑形制，楼名与布局为本项目创作，未按某处古迹测绘。外墙直径约 44 米，36 开间，设四处木梯和一道南门。两块匾额从右往左读，分别是「禾安樓」和「禾安堂」。

### 快速开始

1. 在 Blender 5.3 中打开 Hean_Tulou.blend。贴图均已打包，无需安装附加插件。默认实体视图便于编辑，F12 可渲染当前机位。第 1 帧是日景，第 2 帧是蓝调夜景，默认使用 CPU，可按本机配置改用 GPU。
2. 01–10 集合是建筑与院内道具。90 是单独的景观地台、庭树、竹草和置景，98 是灯光与 6 台相机，99 是棚拍背景。切换视角时，在 98 中取消目标相机的视口隐藏、选中它并按 Ctrl + 数字键盘 0。覆层默认关闭，编辑时可从视口右上角重新启用。
3. Models 文件夹只含建筑主体及配套细节。FBX 保留 307 个网格对象，GLB 按功能合并。门扇单独保留铰链原点。GLB 三级精度分别提供，需要根据镜头距离自行选用。不同格式和渲染器的光照会有差异。
4. Gallery 提供 9 张 Blender Cycles 成图，包含仅在源文件中提供的展示景观和灯光。要复现展示效果，请使用源文件。GLB 与 FBX 中没有植被、地台、相机或灯光。

### 规格

| 文件 | 三角面数 | 网格对象 | 贴图上限 |
| --- | ---: | ---: | ---: |
| Hean_Detail.fbx | 264,876 | 307 | 2048 |
| Hean_LOD0.glb | 264,876 | 15 | 2048 |
| Hean_LOD1.glb | 150,024 | 15 | 1024 |
| Hean_LOD2.glb | 82,348 | 14 | 512 |

- Blender 使用米制，Z 轴朝上，门朝 −Y。精细版建筑包围盒约 47.34 × 47.85 × 14.58 米。原点位于圆心地面附近，入地石基最低为 −0.12 米。
- Textures 提供 9 组无缝材质 PNG。Color 使用 sRGB，Rough 和 Normal 使用非颜色数据，切线法线为 OpenGL +Y。建筑使用其中 8 组，Turf 供展示置景使用。其他饰件使用材质常数。若 FBX 导入器未能映射材质，可根据同名贴图重连。
- UV0 为重复平铺坐标，包含重叠和超出 0–1 的坐标。没有独立光照 UV、烘焙光照、碰撞体或导航网格。供静态建筑可视化使用，未在 Unity 或 Unreal 中配置和测试。
- 庭院、回廊、门洞和楼梯有实体几何。住户门窗为立面，未制作逐户室内。低精度版本逐步简化了窗扇、栏杆、屋瓦和饰件，LOD2 省去了井、陶罐和长凳等小景物。非封闭打印模型。
- 制作方式为 OpenAI Codex 辅助编写 Blender Python 程序和数值纹理程序。模型、字形笔画、植物、材质及灯光由该项目程序生成。未导入第三方扫描件、游戏资源或地图贴图。

## English

He’an Lou is an original interpretation of a circular Fujian tulou with a four-storey timber gallery, 36 bays, four stair cores and a south gate. The courtyard contains a small ceremonial hall and a stone well. The design is fictional and makes no claim of survey accuracy.

Open Hean_Tulou.blend in Blender 5.3. Textures are packed. Render frame 1 for daylight and frame 2 for blue hour. The model uses metres with Z up and the gate facing −Y in Blender. Collections 01–10 contain the building. Collection 90 adds the landscape and plinth for the Blender presentation. Collections 98 and 99 contain the lighting, cameras and backdrop. These presentation collections are excluded from the exchange models.

The table above lists exchange geometry after modifiers. The detailed exterior spans approximately 47.34 × 47.85 × 14.58 m. The FBX retains separate authoring meshes. Each GLB is a standalone detail level grouped by function, with hinged door leaves as separate objects. Select a single level for your shot. The lower levels simplify trim, shutters and timberwork. The well, pottery and benches are omitted from LOD2.

The eight architectural map sets use sRGB base color, linear roughness and tangent-space OpenGL normals. Turf is a ninth, display-only set. Other accent materials use shader values. UV0 uses intentional overlap and repetition. No lightmap UV, collision, navigation, engine project, rig or furnished household interiors are supplied. This asset is designed for static architectural visualization and has open surfaces.

OpenAI Codex assisted with Blender Python scripting, mesh generation, original lettering, procedural texture creation, vegetation and lighting. Renders were produced in Blender Cycles. No third-party scans, game assets or map textures were incorporated.

## 复现与预览

网页预览采用 LOD1 和 Meshopt 压缩几何、WebP 纹理，支持切换五个机位、揭瓦、开合门、线框、暮色和旋转。网页光照与 Blender 渲染不同。网页引用的 Three.js 和 Meshoptimizer 许可见 [Three.js](public/THREE-LICENSE.txt) 和 [Meshoptimizer](public/MESHOPT-LICENSE.txt)。

使用 Node.js 20.20 或更高版本，在仓库根目录执行 `npm ci` 和 `npm run dev`。执行 `npm run build` 生成静态站。网页预览模型已经随仓库提供。

如需重新生成模型，请在新的工作副本内运行以下命令。使用 Blender 5.3、Python 3、NumPy 和 Pillow，确保可以从命令行调用 Blender。生成物会写入 Release 目录，同名文件将被替换。

```sh
python -c "from pathlib import Path; [Path('Release',d).mkdir(parents=True,exist_ok=True) for d in ['Textures','Models','Gallery']]"
python work/surfaces.py
blender -b -P work/publish.py -- save
blender -b -P work/ship.py -- 0
blender -b -P work/ship.py -- 1
blender -b -P work/ship.py -- 2
blender -b -P work/roundtrip.py
node work/pack-web.mjs
```

## 下一站 · Where to next?

<table>
<tr>
<td align="center" width="33%"><a href="https://ironadd.github.io/pingyao-3d/"><img width="235" src="https://raw.githubusercontent.com/ironadd/ironadd.github.io/main/assets/pingyao.webp" alt="平遥古城 · Ancient City of Pingyao"><br><strong>平遥古城</strong><br><sub>Ancient City of Pingyao</sub></a><br><a href="https://github.com/ironadd/pingyao-3d">源码 · Code</a></td>
<td align="center" width="33%"><a href="https://ironadd.github.io/gugong-3d/"><img width="235" src="https://raw.githubusercontent.com/ironadd/ironadd.github.io/main/assets/gugong.webp" alt="故宫 · The Forbidden City"><br><strong>故宫</strong><br><sub>The Forbidden City</sub></a><br><a href="https://github.com/ironadd/gugong-3d">源码 · Code</a></td>
<td align="center" width="33%"><a href="https://ironadd.github.io/beiyue-hengshan-3d/"><img width="235" src="https://raw.githubusercontent.com/ironadd/ironadd.github.io/main/assets/beiyue-hengshan.webp" alt="北岳恒山 · Mount Heng, Shanxi"><br><strong>北岳恒山</strong><br><sub>Mount Heng, Shanxi</sub></a><br><a href="https://github.com/ironadd/beiyue-hengshan-3d">源码 · Code</a></td>
</tr>
</table>

**[山河入境 · 数字中国 3D 山河](https://ironadd.github.io/)**　·　[查找游线 · Find a route](https://ironadd.github.io/#routes)　·　[系列索引 · All 35 projects](https://github.com/ironadd/ironadd.github.io)

---

**[访问统计说明 · Privacy](https://ironadd.github.io/privacy.html)**　官方演示页只按日期和项目汇总浏览次数，不设置统计 Cookie。自行部署的副本不会上报。

The official demo counts page views by day and project. No analytics cookies. Self-hosted copies do not report.
