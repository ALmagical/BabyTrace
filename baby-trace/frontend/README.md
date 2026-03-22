# BabyTrace Frontend

Flutter 移动端应用

## 技术栈

- **Framework**: Flutter 3.x
- **State Management**: Provider + Riverpod
- **HTTP Client**: Dio
- **Local Storage**: flutter_secure_storage
- **Navigation**: go_router

## 快速开始

### 1. 安装依赖

```bash
flutter pub get
```

### 2. 配置 API 地址

编辑 `lib/services/api_client.dart`：

```dart
static const String baseUrl = 'http://YOUR_SERVER_IP:8000/api/v1';
```

**注意**：
- 模拟器使用：`http://10.0.2.2:8000/api/v1` (Android) 或 `http://localhost:8000/api/v1` (iOS)
- 真机使用：`http://YOUR_COMPUTER_IP:8000/api/v1`

### 3. 运行应用

```bash
# 查看可用设备
flutter devices

# 运行
flutter run

# 指定设备
flutter run -d <device_id>
```

## 功能特性

### 登录注册

- ✅ 手机号 + 验证码登录
- ✅ 邮箱 + 密码登录
- ✅ 用户注册
- ✅ Token 安全存储

### 表单验证

- ✅ 手机号格式验证（11 位，1 开头）
- ✅ 邮箱格式验证
- ✅ 密码长度验证（最少 6 位）
- ✅ 验证码长度验证（6 位）

## 项目结构

```
frontend/
├── lib/
│   ├── main.dart              # 应用入口
│   ├── app.dart               # 应用配置
│   ├── config/                # 配置
│   │   ├── theme.dart         # 主题
│   │   └── routes.dart        # 路由
│   ├── models/                # 数据模型
│   │   ├── user.dart
│   │   ├── pregnancy.dart
│   │   └── records.dart
│   ├── providers/             # 状态管理
│   │   ├── auth_provider.dart
│   │   └── pregnancy_provider.dart
│   ├── screens/               # 页面
│   │   ├── login/
│   │   ├── home/
│   │   ├── pregnancy/
│   │   ├── records/
│   │   └── profile/
│   ├── services/              # 服务层
│   │   ├── api_client.dart
│   │   └── auth_service.dart
│   └── utils/                 # 工具类
├── test/                      # 测试
└── pubspec.yaml               # 依赖配置
```

## 测试

```bash
# 运行测试
flutter test

# 带覆盖率
flutter test --coverage
```

## 构建发布

### Android

```bash
# Debug APK
flutter build apk

# Release APK
flutter build apk --release

# App Bundle (Play Store)
flutter build appbundle --release
```

### iOS

```bash
flutter build ios
```

## 常见问题

### Q: 无法连接后端？
A: 
1. 检查后端是否启动：`curl http://localhost:8000/health`
2. 检查 API 地址配置
3. 模拟器使用 `10.0.2.2` 而非 `localhost`
4. 真机确保在同一 WiFi 网络

### Q: Token 丢失？
A: Token 存储在 `flutter_secure_storage`，卸载应用会清除。确保在 `AuthProvider` 中正确保存和加载。

### Q: 热重载不生效？
A: 
- Provider 状态变更需要 `notifyListeners()`
- UI 需要使用 `Consumer` 或 `context.watch`
- 某些更改需要完全重启

## 开发建议

1. **状态管理**：
   - 全局状态用 Provider
   - 页面状态用 StatefulWidget
   - 复杂状态考虑 Riverpod

2. **网络请求**：
   - 统一在 Service 层处理
   - 使用拦截器处理 Token
   - 添加错误处理和重试

3. **UI 开发**：
   - 使用 Theme 保持一致性
   - 组件化复用
   - 适配不同屏幕尺寸

4. **安全**：
   - 敏感数据用 `flutter_secure_storage`
   - 不在代码中硬编码密钥
   - 生产环境启用 HTTPS
