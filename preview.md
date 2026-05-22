toolName: todo_write
            
status: success
          
Todos updated: 3 items
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\shoe_analysis_service.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\color_analyzer.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\dirt_analyzer.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\material_analyzer.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\models.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\openai_service.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\llm_service.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\sse_manager.py
          

        
            
toolName: view_files
            
status: success
          
            
filePath: d:\QQFiles\ShoesRecognition\shoes-backend\app\services\__init__.py
          

        
            
toolName: todo_write
            
status: success
          
Todos updated: 3 items
          
我已经完整阅读了所有源代码，下面将鞋子识别和特征提取的关键算法以伪代码和流程图的形式展示出来。

---

## 一、整体分析流程（主流程图）

```
┌─────────────────────────────────────────────────────────────┐
│                    输入: 鞋子图片                             │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
┌──────────────────────────────────────────────────────────────┐
│  Step 1: 鞋子检测 (YOLO目标检测模型)                          │
│  → 输出: 每只鞋子的边界框 bbox + 置信度 + 裁剪图              │
└──────────────────────┬──────────────────────────────────────┘
                       ▼
          ┌────────────┴────────────┐
          │  检测到鞋子？            │
          └────┬──────────────┬─────┘
            否 │              │ 是
               ▼              ▼
          返回空结果    ┌─────────────────────────────────────┐
                        │  对每只鞋子并行执行以下5项分析:        │
                        │  ┌─────────────────────────────┐    │
                        │  │ Step 2a: 品牌检测 (YOLO)     │    │
                        │  ├─────────────────────────────┤    │
                        │  │ Step 2b: 类别分类 (FastAI)   │    │
                        │  ├─────────────────────────────┤    │
                        │  │ Step 2c: 颜色分析 (CV+KMeans)│    │
                        │  ├─────────────────────────────┤    │
                        │  │ Step 2d: 脏污分析 (CV)       │    │
                        │  ├─────────────────────────────┤    │
                        │  │ Step 2e: 材质分析 (CV+特征)  │    │
                        │  └─────────────────────────────┘    │
                        └──────────────┬──────────────────────┘
                                       ▼
                        ┌──────────────────────────────────────┐
                        │  Step 3: 汇总 → ShoeAnalysisResult   │
                        └──────────────┬──────────────────────┘
                                       ▼
                        ┌──────────────────────────────────────┐
                        │  Step 4: LLM生成洗护建议 (可选)       │
                        │  → 将图片+特征送入大模型              │
                        │  → LLM可覆盖/修正系统识别结果         │
                        └──────────────┬──────────────────────┘
                                       ▼
                              输出: 完整分析结果
```

---

## 二、鞋子检测算法（YOLO 目标检测）

**源文件**: [shoe_analysis_service.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/shoe_analysis_service.py#L140-L176)

```
算法: _detect_shoes(image_path, confidence_threshold)
─────────────────────────────────────────────────
输入: 图片路径, 置信度阈值
输出: List[ShoeDetection]  (边界框 + 置信度 + 裁剪图)

1.  image ← cv2.imread(image_path)
2.  results ← YOLO_detection_model(image, conf=confidence_threshold)
3.  detections ← []
4.  FOR result IN results:
5.      FOR each (box, conf) IN result.boxes:
6.          (x1, y1, x2, y2) ← map(int, box)
7.          裁剪边界到图片范围内:  x1=max(0,x1), y1=max(0,y1), ...
8.          cropped ← image[y1:y2, x1:x2]     // 裁剪出鞋子区域
9.          detections.append(ShoeDetection(bbox, conf, cropped))
10. RETURN detections
```

---

## 三、品牌检测算法（YOLO 品牌分类模型）

**源文件**: [shoe_analysis_service.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/shoe_analysis_service.py#L178-L210)

```
算法: _detect_brand(cropped_image)
─────────────────────────────────────────────────
输入: 裁剪后的鞋子图像
输出: BrandDetection(品牌名, 置信度, 所有品牌概率)

1.  将 cropped_image 保存为临时文件 temp_brand.jpg
2.  results ← YOLO_brand_model(temp_brand.jpg)
3.  best_brand ← "未知", best_conf ← 0.0, all_brands ← {}
4.  FOR result IN results:
5.      FOR each box IN result.boxes:
6.          conf ← box.confidence
7.          cls_id ← box.class_id
8.          raw_name ← result.names[cls_id]
9.          brand_name ← brand_name_map[raw_name]   // 映射中文名
10.         all_brands[brand_name] ← conf
11.         IF conf > best_conf:
12.             best_conf ← conf, best_brand ← brand_name
13. 删除临时文件
14. RETURN BrandDetection(best_brand, best_conf, all_brands)

品牌映射表:
  adidas → Adidas, anta_0_00065 → 361°, erke → 鸿星尔克,
  lining → 李宁, nb → New Balance, nike → Nike, ...
```

---

## 四、类别分类算法（FastAI ResNet34 分类模型）

**源文件**: [shoe_analysis_service.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/shoe_analysis_service.py#L212-L244)

```
算法: _classify_category(cropped_image)
─────────────────────────────────────────────────
输入: 裁剪后的鞋子图像
输出: CategoryDetection(类别名, 置信度, 所有类别概率)

1.  将 cropped_image 保存为临时文件 temp_category.jpg
2.  (category, idx, probs) ← FastAI_model.predict(temp_category.jpg)
3.  confidence ← probs[idx]
4.  all_categories ← {}
5.  FOR i IN range(len(probs)):
6.      all_categories[vocab[i]] ← probs[i]
7.  删除临时文件
8.  RETURN CategoryDetection(category, confidence, all_categories)
```

---

## 五、颜色分析算法（KMeans 聚类 + HSV 颜色查找表）

**源文件**: [color_analyzer.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/color_analyzer.py#L61-L110)

```
算法: ColorAnalyzer.analyze(cropped_image)
─────────────────────────────────────────────────
输入: 裁剪后的鞋子图像
输出: ColorAnalysis(主色列表, 主色名, 调色板)

1.  rgb_image ← BGR2RGB(cropped_image)
2.  hsv_image ← BGR2HSV(cropped_image)
3.  pixels_rgb ← rgb_image.reshape(-1, 3)   // 展平为像素矩阵
4.  pixels_hsv ← hsv_image.reshape(-1, 3)

   ┌─────────── KMeans 聚类 ───────────┐
5. │ kmeans ← KMeans(n_clusters=6)      │
6. │ kmeans.fit(pixels_rgb)             │
7. │ colors ← kmeans.cluster_centers_   │  // 6个聚类中心(RGB)
8. │ labels ← kmeans.labels_            │  // 每个像素的簇标签
   └────────────────────────────────────┘

9.  FOR each cluster_i, color_rgb IN colors:
10.     ratio ← count(labels==i) / total_pixels
11.     IF ratio < 0.02: SKIP   // 忽略占比<2%的颜色
12.     avg_hsv ← pixels_hsv[labels==i] 的均值
13.     color_name ← get_color_name_hsv(color_rgb, avg_hsv)
14.     dominant_colors.append((color_name, ratio))

15. dominant_colors ← 按ratio降序排序
16. merged_colors ← 合并同名颜色(比例相加)
17. RETURN ColorAnalysis(merged_colors[:3], merged_colors[0].name, 调色板)
```

### 颜色命名子算法

```
算法: get_color_name_hsv(rgb, avg_hsv)
─────────────────────────────────────────────────
输入: RGB值, HSV均值
输出: 中文颜色名

1.  h ← avg_hsv[0], s ← avg_hsv[1]/255, v ← avg_hsv[2]/255
2.  FOR rule IN COLOR_TABLE:     // 30条HSV区间规则
3.      IF h 在 [h_min, h_max) 范围内
4.       AND s 在 [s_min, s_max) 范围内
5.       AND v 在 [v_min, v_max) 范围内:
6.          RETURN rule.name      // 如 "红色", "深蓝色", "浅灰色"
7.  RETURN "灰色"                 // 默认

COLOR_TABLE 示例规则:
  黑色: S<0.12, V<0.15
  白色: S<0.12, V>0.85
  红色: H∈[0,10)或[170,180), S>0.6, V>0.4
  深蓝色: H∈[140,165), S∈[0.12,0.5), V<0.4
  ...
```

---

## 六、脏污分析算法（多特征融合评分）

**源文件**: [dirt_analyzer.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/dirt_analyzer.py#L12-L79)

```
算法: DirtAnalyzer.analyze(cropped_image)
─────────────────────────────────────────────────
输入: 裁剪后的鞋子图像
输出: DirtAnalysis(脏污等级, 脏污评分, 污渍区域, 是否有污渍)

   ┌─────── Step A: 构建脏污掩膜 ───────┐
1. │ hsv ← BGR2HSV(image)               │
2. │ gray ← BGR2GRAY(image)             │
3. │                                     │
4. │ brown_mask:   H∈[8,30], S≥40,      │
5. │               V∈[40,200]            │  // 棕色污渍
6. │ dark_mask:    V<80, S<60            │  // 暗色污渍
7. │ yellow_mask:  H∈[20,35], S≥40,      │
8. │               V∈[100,220]           │  // 黄色污渍
9. │                                     │
10.│ dirt_mask ← brown | dark | yellow   │
11.│ dirt_mask ← 形态学开运算(3×3)        │  // 去噪
12.│ dirt_mask ← 形态学闭运算(7×7)        │  // 填充
   └─────────────────────────────────────┘

   ┌─────── Step B: 计算三个评分维度 ───────┐
13.│ dirt_ratio = 脏污像素数 / 总像素数      │  // 权重 0.50
14.│                                         │
15.│ edges ← Laplacian(GaussianBlur(gray))  │
16.│ edge_dirt_score = min(Var(edges)/2000,1)│  // 权重 0.25
17.│                                         │
18.│ local_var ← 局部灰度方差(15×15窗口)     │
19.│ unevenness = mean(local_var > 400)      │  // 权重 0.25
   └─────────────────────────────────────────┘

   ┌─────── Step C: 融合评分 & 分级 ───────┐
20.│ combined = dirt_ratio×0.5              │
21.│         + edge_dirt_score×0.25          │
22.│         + unevenness×0.25               │
23.│                                         │
24.│ IF combined < 0.05  → "clean"           │
25.│ IF combined < 0.15  → "light"           │
26.│ IF combined < 0.30  → "moderate"        │
27.│ ELSE                → "heavy"           │
   └─────────────────────────────────────────┘

   ┌─────── Step D: 定位污渍区域 ───────┐
28.│ contours ← findContours(dirt_mask)  │
29.│ FOR cnt IN contours:                │
30.│     IF area > 图片面积×0.001:       │
31.│         记录 boundingRect + area    │
32.│ 按面积降序排序, 取前5个              │
   └─────────────────────────────────────┘

33. RETURN DirtAnalysis(dirt_level, combined, dirt_areas[:5], has_stains)
```

### 脏污评分融合公式

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  combined_score = 0.50 × dirt_ratio                        │
│                 + 0.25 × edge_dirt_score                   │
│                 + 0.25 × unevenness                         │
│                                                             │
│  其中:                                                      │
│  • dirt_ratio     = 脏污掩膜像素占比 (颜色空间过滤)         │
│  • edge_dirt_score = min(Laplacian方差 / 2000, 1.0)        │
│  • unevenness     = 局部灰度方差>400的像素占比              │
│                                                             │
│  分级阈值:                                                   │
│  [0, 0.05) → clean    [0.05, 0.15) → light                │
│  [0.15, 0.30) → moderate   [0.30, 1.0] → heavy            │
└─────────────────────────────────────────────────────────────┘
```

---

## 七、材质分析算法（7维特征向量 + 加权距离匹配）

**源文件**: [material_analyzer.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/material_analyzer.py#L48-L85)

```
算法: MaterialAnalyzer.analyze(cropped_image)
─────────────────────────────────────────────────
输入: 裁剪后的鞋子图像
输出: MaterialAnalysis(材质名, 置信度, 所有材质评分)

   ┌─────── Step A: 提取7维特征向量 ───────┐
1. │ gray ← BGR2GRAY(image)                │
2. │ hsv ← BGR2HSV(image)                  │
3. │                                       │
4. │ texture     ← StdDev(gray) / 80       │  // 纹理度
5. │ gloss       ← 高亮像素比×(1-饱和度×0.5)│  // 光泽度
6. │ roughness   ← Var(Laplacian(gray))/500│  // 粗糙度
7. │ weave       ← FFT中频段能量比          │  // 编织度
8. │ smoothness  ← 1 - mean(|gray-blur|)/255│  // 平滑度
9. │ uniformity  ← 1 - (H_std×0.4+S_std×0.6)│ // 颜色均匀度
10.│ edge_density← Canny边缘像素比×5       │  // 边缘密度
   └────────────────────────────────────────┘

   ┌─────── Step B: 与材质模板匹配 ───────┐
11.│ FOR material, template IN MATERIAL_FEATURES:│
12.│   weighted_diff ← 0                        │
13.│   FOR feature_key, weight IN WEIGHTS:       │
14.│     diff ← |measured[key] - template[key]|  │
15.│     weighted_diff += diff × weight          │
16.│   match_score ← max(0, 1 - weighted_diff)  │
17.│   material_scores[material] ← match_score   │
   └────────────────────────────────────────────┘

18. best_material ← 得分最高的材质
19. IF best_confidence < 0.30: best_material ← "混合材质"
20. RETURN MaterialAnalysis(best_material, best_confidence, all_scores)
```

### 材质特征权重表

```
┌──────────────┬────────┬──────────────────────────────────────────────┐
│   特征维度    │  权重  │  计算方法                                    │
├──────────────┼────────┼──────────────────────────────────────────────┤
│ texture      │ 0.15   │ 灰度标准差 / 80                              │
│ gloss        │ 0.20   │ 高亮像素占比 × (1 - 平均饱和度×0.5)          │
│ roughness    │ 0.15   │ Laplacian 方差 / 500                         │
│ weave        │ 0.20   │ FFT 中频环形区域能量 / 总能量                 │
│ smoothness   │ 0.10   │ 1 - (原图与高斯模糊的差值均值 / 255)         │
│ uniformity   │ 0.10   │ 1 - (H通道标准差×0.4 + S通道标准差×0.6)     │
│ edge_density │ 0.10   │ Canny边缘像素占比 × 5                        │
└──────────────┴────────┴──────────────────────────────────────────────┘

材质模板 (MATERIAL_FEATURES):
┌──────────────┬─────────┬────────┬──────────┬────────┬────────────┬──────────┬──────────────┐
│    材质       │ texture │ gloss  │ roughness│ weave  │ smoothness │ uniformity│ edge_density │
├──────────────┼─────────┼────────┼──────────┼────────┼────────────┼──────────┼──────────────┤
│ 网面/织物     │  0.8    │  0.2   │   0.6    │  0.9   │    0.2     │   0.3    │    0.8       │
│ 皮革         │  0.3    │  0.7   │   0.2    │  0.1   │    0.8     │   0.8    │    0.2       │
│ 合成革/PU    │  0.2    │  0.8   │   0.1    │  0.0   │    0.9     │   0.9    │    0.1       │
│ 帆布         │  0.9    │  0.1   │   0.7    │  0.95  │    0.1     │   0.4    │    0.7       │
│ 麂皮/绒面    │  0.7    │  0.1   │   0.8    │  0.3   │    0.3     │   0.5    │    0.4       │
│ 橡胶         │  0.1    │  0.4   │   0.3    │  0.0   │    0.6     │   0.7    │    0.1       │
└──────────────┴─────────┴────────┴──────────┴────────┴────────────┴──────────┴──────────────┘
```

### 匹配评分公式

```
match_score = max(0, 1 - Σ weight_i × |measured_i - template_i|)
```

---

## 八、LLM 特征修正算法（大模型二次识别覆盖）

**源文件**: [llm_service.py](file:///d:/QQFiles/ShoesRecognition/shoes-backend/app/services/llm_service.py#L27-L120)

```
算法: LLMService.generate_recommendations(analysis)
─────────────────────────────────────────────────
输入: ShoeAnalysisResult (系统识别结果)
输出: {washing: 洗涤建议, care: 保养建议, llm_features: LLM修正特征}

   ┌─────── Step A: 构建多模态Prompt ───────┐
1. │ prompt ← 包含系统识别的品牌/类别/材质/  │
2. │          颜色/脏污信息 + 要求LLM重新识别 │
3. │ content ← [                           │
4. │   {type:"image_url", url: base64图},   │
5. │   {type:"text", text: prompt}          │
6. │ ]                                     │
   └────────────────────────────────────────┘

   ┌─────── Step B: 调用LLM ───────┐
7. │ response ← OpenAI.chat.completions    │
8. │             .create(model, messages)   │
9. │ content_text ← response.content       │
   └────────────────────────────────┘

   ┌─────── Step C: 提取LLM修正特征 ───────┐
10.│ llm_features ← 从回复中解析JSON:       │
11.│   {brand, category, material,          │
12.│    primary_color, secondary_colors,    │
13.│    dirt_level, has_stains, confidence} │
   └────────────────────────────────────────┘

   ┌─────── Step D: 用LLM结果覆盖系统识别 ───────┐
14.│ IF llm_features 存在:                       │
15.│   analysis.brand.brand ← llm.brand          │
16.│   analysis.category.category ← llm.category │
17.│   analysis.material.material ← llm.material │
18.│   analysis.colors.primary_color ← llm.color │
19.│   analysis.dirt.dirt_level ← llm.dirt_level │
20.│   analysis.dirt.has_stains ← llm.has_stains │
   └──────────────────────────────────────────────┘

   ┌─────── Step E: 拆分洗护建议 ───────┐
21.│ 按 "###" 分割回复文本               │
22.│ 含"洗涤/清洗/步骤" → washing       │
23.│ 含"保养/维护/存放" → care          │
24.│ 含"注意/禁止/警告" → 附加到washing │
   └─────────────────────────────────────┘

25. RETURN {washing, care, llm_features}
```

---

## 九、算法架构总览

```
┌─────────────────────────────────────────────────────────────────────┐
│                        鞋子识别与特征提取架构                         │
├─────────────┬───────────────────────────────────────────────────────┤
│   检测层     │  YOLO目标检测 → 定位鞋子边界框 + 裁剪                 │
├─────────────┼───────────────────────────────────────────────────────┤
│   识别层     │  YOLO品牌检测 (10类品牌)                              │
│             │  FastAI ResNet34类别分类 (多类鞋型)                    │
├─────────────┼───────────────────────────────────────────────────────┤
│   特征层     │  颜色: KMeans聚类(6簇) + HSV查找表命名               │
│             │  脏污: 三维融合评分 (颜色掩膜+边缘+不均匀度)          │
│             │  材质: 7维特征向量 + 加权距离模板匹配                   │
├─────────────┼───────────────────────────────────────────────────────┤
│   修正层     │  LLM多模态识别 → 覆盖/修正系统识别结果               │
├─────────────┼───────────────────────────────────────────────────────┤
│   建议层     │  LLM生成洗涤步骤 + 保养建议                          │
└─────────────┴───────────────────────────────────────────────────────┘
```

---

### 核心算法要点总结

| 算法 | 核心技术 | 关键参数 |
|------|---------|---------|
| 鞋子检测 | YOLO 目标检测 | conf ≥ 0.5 |
| 品牌识别 | YOLO 分类 | 10类品牌映射 |
| 类别分类 | FastAI ResNet34 | 概率分布输出 |
| 颜色分析 | KMeans(n=6) + HSV查找表 | 忽略占比<2%的颜色 |
| 脏污分析 | 三维加权融合 | 权重: 0.50/0.25/0.25, 阈值: 0.05/0.15/0.30 |
| 材质分析 | 7维特征 + 加权距离匹配 | 6种材质模板, 置信度<0.3→"混合材质" |
| LLM修正 | 多模态大模型 | 图片+特征→JSON覆盖 |
        
            
toolName: todo_write
            
status: success
          
Todos updated: 3 items
          
以上就是 `services` 目录中鞋子识别和特征提取的全部关键算法的伪代码与流程图展示。整个系统采用了**检测→识别→特征提取→LLM修正**的四层架构，其中最核心的算法亮点是：

1. **脏污分析**的三维融合评分（颜色掩膜 × 0.5 + 边缘方差 × 0.25 + 局部不均匀度 × 0.25）
2. **材质分析**的7维特征向量模板匹配（尤其利用了FFT频域特征检测编织纹理）
3. **颜色分析**的KMeans聚类 + HSV查找表命名策略
4. **LLM修正**机制——用大模型的多模态能力二次校验并覆盖系统识别结果