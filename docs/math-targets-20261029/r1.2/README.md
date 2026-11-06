# Math Targets M01–M16 · r1.2 设计资料

> **2026-11-01 用户统一修订**：全部 r1.2 设计稿已按用户统一画面规范就地更新——无底部时间进度条、坐标网格铺满画幅、轴箭头延伸至画幅边缘、无结尾空白/白帧。实现前必须先读仓库根 [`ANIMATION_STYLE_GUIDE.md`](../../../ANIMATION_STYLE_GUIDE.md)（repo 根：`Manims/ANIMATION_STYLE_GUIDE.md`）§2 与 §3.3；共享细则见 `_shared/身份色与时间语法-r1.2.md`。模型时间映射、运动范围与数学含义未改。

本目录收录 M01–M07 各片与 M08–M16 定义簇的 r1.2 分镜设计稿，以及全局首轮索引、r1.2 变更 diff、各稿共同引用的身份色/时间语法和静态样张说明。设计稿正文源自 `/workspace/manims-brief/math-targets-20261029/`，但已在本地按 r1.1/r1.2 迭代与 2026-11-01 用户统一修订改写，**不再等同原文复制**。样张 SVG/PNG 资产未修改，仅作历史构图参考，**不是**现行权威样张。

## 分镜设计稿

- [M01 滞环设计稿](hysteresis/设计稿.md)
- [M02 相平面设计稿](phase_plane/设计稿.md)
- [M03 有限时域连续依赖设计稿](continuous_dependence/设计稿.md)
- [M04 原点归约设计稿](m04_origin_reduction/设计稿.md)
- [M05 LTV 反例设计稿](m05_ltv_counterexample/设计稿.md)
- [M06 平衡常数设计稿](m06_equilibrium_constant/设计稿.md)
- [M07 移动参考设计稿](m07_moving_reference/设计稿.md)
- [M08–M16 定义簇设计稿](m08_16_definition_cluster/设计稿.md)

## 全局导航与变更

- [视觉分镜首轮索引（2026-10-29）](视觉分镜-首轮索引-20261029.md)
- [视觉分镜 r1.2 diff 清单](视觉分镜-r1.2-diff.md)

## 共享资料

- [共享身份色与时间语法](_shared/身份色与时间语法-r1.2.md)
- [共享静态样张说明](_shared/样张说明-r1.2.md)
- [静态构图样张 SVG](_shared/static-comps-m01-m03-m05-m07.svg)
- [静态构图样张 PNG](_shared/static-comps-m01-m03-m05-m07.png)

样张仅作历史构图参考，不代表已验证成片，也不代表 2026-11-01 统一规范。实现前以仓库根 `ANIMATION_STYLE_GUIDE.md` 与本目录各稿正文为准。数学合并稿、数学审稿记录和其它动画卡的数学设计仍以工作 brief 中的对应文件为准；本目录只收录 r1.2 视觉分镜设计材料，不含 Manim 源码与最终成片。
