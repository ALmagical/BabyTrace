import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';

import '../../providers/auth_provider.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _phoneController = TextEditingController();
  final _codeController = TextEditingController();
  final _passwordController = TextEditingController();
  final _emailController = TextEditingController();
  final _nicknameController = TextEditingController();
  
  bool _isLogin = true;
  bool _useSmsLogin = true; // Toggle between SMS code and password login
  bool _codeSent = false;
  int _countdown = 0;
  
  @override
  void dispose() {
    _phoneController.dispose();
    _codeController.dispose();
    _passwordController.dispose();
    _emailController.dispose();
    _nicknameController.dispose();
    super.dispose();
  }

  void _startCountdown() {
    setState(() {
      _countdown = 60;
      _codeSent = true;
    });
    
    // Simulate countdown
    Future.delayed(const Duration(seconds: 1), () {
      if (!mounted) return;
      setState(() {
        _countdown--;
      });
      if (_countdown > 0) {
        _startCountdown();
      }
    });
  }

  Future<void> _handleSendCode() async {
    if (_phoneController.text.length != 11) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('请输入 11 位手机号')),
      );
      return;
    }

    final authProvider = context.read<AuthProvider>();
    final success = await authProvider.sendVerificationCode(_phoneController.text);
    
    if (success && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('验证码已发送（请查看控制台）')),
      );
      _startCountdown();
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('发送失败，请稍后重试')),
      );
    }
  }

  Future<void> _handleSubmit() async {
    if (!_formKey.currentState!.validate()) return;

    final authProvider = context.read<AuthProvider>();
    bool success;

    if (_isLogin) {
      if (_useSmsLogin) {
        success = await authProvider.loginWithSms(
          _phoneController.text,
          _codeController.text,
        );
      } else {
        success = await authProvider.login(
          _emailController.text,
          _passwordController.text,
        );
      }
    } else {
      success = await authProvider.register(
        _emailController.text,
        _passwordController.text,
        _nicknameController.text,
        _phoneController.text,
      );
    }

    if (success && mounted) {
      context.go('/home');
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('操作失败，请检查输入')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          child: Padding(
            padding: const EdgeInsets.all(24.0),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const SizedBox(height: 40),
                // Logo
                const Icon(
                  Icons.pregnant_woman,
                  size: 80,
                  color: Color(0xFFE91E63),
                ),
                const SizedBox(height: 16),
                Text(
                  'BabyTrace',
                  style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: const Color(0xFFE91E63),
                  ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 8),
                Text(
                  '记录孕期的美好时光',
                  style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                    color: Colors.grey[600],
                  ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 48),

                // Form
                Form(
                  key: _formKey,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      // Registration fields
                      if (!_isLogin) ...[
                        TextFormField(
                          controller: _emailController,
                          keyboardType: TextInputType.emailAddress,
                          decoration: const InputDecoration(
                            labelText: '邮箱',
                            prefixIcon: Icon(Icons.email),
                          ),
                          validator: (value) {
                            if (value!.isEmpty) {
                              return '请输入邮箱';
                            }
                            if (!value.contains('@')) {
                              return '请输入有效的邮箱';
                            }
                            return null;
                          },
                        ),
                        const SizedBox(height: 16),
                        TextFormField(
                          controller: _nicknameController,
                          decoration: const InputDecoration(
                            labelText: '昵称',
                            prefixIcon: Icon(Icons.person),
                          ),
                          validator: (value) {
                            if (!_isLogin && value!.isEmpty) {
                              return '请输入昵称';
                            }
                            return null;
                          },
                        ),
                        const SizedBox(height: 16),
                      ],

                      // Phone number field
                      TextFormField(
                        controller: _phoneController,
                        keyboardType: TextInputType.phone,
                        inputFormatters: [
                          FilteringTextInputFormatter.digitsOnly,
                          LengthLimitingTextInputFormatter(11),
                        ],
                        decoration: InputDecoration(
                          labelText: '手机号',
                          prefixIcon: const Icon(Icons.phone),
                          suffixIcon: _isLogin && _useSmsLogin
                              ? ElevatedButton(
                                  onPressed: _countdown > 0 ? null : _handleSendCode,
                                  child: Text(
                                    _countdown > 0 ? '$_countdown 秒' : '获取验证码',
                                    style: const TextStyle(fontSize: 12),
                                  ),
                                )
                              : null,
                        ),
                        validator: (value) {
                          if (value!.isEmpty) {
                            return '请输入手机号';
                          }
                          if (value.length != 11) {
                            return '请输入 11 位手机号';
                          }
                          if (!value.startsWith('1')) {
                            return '手机号必须以 1 开头';
                          }
                          return null;
                        },
                      ),
                      const SizedBox(height: 16),

                      // Login method toggle
                      if (_isLogin) ...[
                        Row(
                          children: [
                            Expanded(
                              child: RadioListTile<bool>(
                                title: const Text('验证码登录'),
                                value: true,
                                groupValue: _useSmsLogin,
                                onChanged: (value) {
                                  setState(() {
                                    _useSmsLogin = value!;
                                  });
                                },
                                contentPadding: EdgeInsets.zero,
                              ),
                            ),
                            Expanded(
                              child: RadioListTile<bool>(
                                title: const Text('密码登录'),
                                value: false,
                                groupValue: _useSmsLogin,
                                onChanged: (value) {
                                  setState(() {
                                    _useSmsLogin = value!;
                                  });
                                },
                                contentPadding: EdgeInsets.zero,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 16),
                      ],

                      // Verification code or password field
                      if (_isLogin && _useSmsLogin)
                        TextFormField(
                          controller: _codeController,
                          keyboardType: TextInputType.number,
                          inputFormatters: [
                            FilteringTextInputFormatter.digitsOnly,
                            LengthLimitingTextInputFormatter(6),
                          ],
                          decoration: const InputDecoration(
                            labelText: '验证码',
                            prefixIcon: Icon(Icons.security),
                          ),
                          validator: (value) {
                            if (_isLogin && _useSmsLogin && value!.isEmpty) {
                              return '请输入验证码';
                            }
                            if (_isLogin && _useSmsLogin && value.length != 6) {
                              return '请输入 6 位验证码';
                            }
                            return null;
                          },
                        )
                      else if (_isLogin && !_useSmsLogin)
                        TextFormField(
                          controller: _passwordController,
                          obscureText: true,
                          decoration: const InputDecoration(
                            labelText: '密码',
                            prefixIcon: Icon(Icons.lock),
                          ),
                          validator: (value) {
                            if (value!.isEmpty) {
                              return '请输入密码';
                            }
                            if (value.length < 6) {
                              return '密码至少 6 位';
                            }
                            return null;
                          },
                        )
                      else if (!_isLogin)
                        TextFormField(
                          controller: _passwordController,
                          obscureText: true,
                          decoration: const InputDecoration(
                            labelText: '密码',
                            prefixIcon: Icon(Icons.lock),
                          ),
                          validator: (value) {
                            if (value!.isEmpty) {
                              return '请输入密码';
                            }
                            if (value.length < 6) {
                              return '密码至少 6 位';
                            }
                            return null;
                          },
                        ),

                      const SizedBox(height: 24),

                      // Submit button
                      Consumer<AuthProvider>(
                        builder: (context, authProvider, child) {
                          return ElevatedButton(
                            onPressed: authProvider.isLoading ? null : _handleSubmit,
                            child: Padding(
                              padding: const EdgeInsets.all(12.0),
                              child: authProvider.isLoading
                                  ? const SizedBox(
                                      height: 20,
                                      width: 20,
                                      child: CircularProgressIndicator(
                                        strokeWidth: 2,
                                        valueColor: AlwaysStoppedAnimation<Color>(
                                          Colors.white,
                                        ),
                                      ),
                                    )
                                  : Text(
                                      _isLogin ? '登录' : '注册',
                                      style: const TextStyle(fontSize: 16),
                                    ),
                            ),
                          );
                        },
                      ),
                    ],
                  ),
                ),

                const SizedBox(height: 24),

                // Toggle login/register
                TextButton(
                  onPressed: () {
                    setState(() {
                      _isLogin = !_isLogin;
                    });
                  },
                  child: Text(
                    _isLogin ? '没有账号？立即注册' : '已有账号？立即登录',
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
