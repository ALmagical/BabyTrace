import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'dart:convert';

import '../models/user.dart';
import '../services/auth_service.dart';

class AuthProvider extends ChangeNotifier {
  final AuthService _authService = AuthService();
  final FlutterSecureStorage _storage = const FlutterSecureStorage();
  
  User? _currentUser;
  String? _token;
  int? _tokenExpiry;
  bool _isLoading = false;
  bool _isInitialized = false;

  User? get currentUser => _currentUser;
  String? get token => _token;
  bool get isLoading => _isLoading;
  bool get isAuthenticated => _currentUser != null && _token != null;

  /// Initialize auth state from storage
  Future<void> init() async {
    if (_isInitialized) return;
    
    try {
      final token = await _storage.read(key: 'access_token');
      final userJson = await _storage.read(key: 'user_data');
      
      if (token != null && userJson != null) {
        _token = token;
        _currentUser = User.fromJson(json.decode(userJson));
      }
    } catch (e) {
      debugPrint('Error loading auth data: $e');
    } finally {
      _isInitialized = true;
      notifyListeners();
    }
  }

  /// Login with email and password
  Future<bool> login(String email, String password) async {
    _isLoading = true;
    notifyListeners();

    try {
      final result = await _authService.login(email, password);
      await _saveAuthData(result);
      return true;
    } catch (e) {
      debugPrint('Login error: $e');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Login with phone and verification code
  Future<bool> loginWithSms(String phone, String code) async {
    _isLoading = true;
    notifyListeners();

    try {
      final result = await _authService.loginWithSms(phone, code);
      await _saveAuthData(result);
      return true;
    } catch (e) {
      debugPrint('SMS login error: $e');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Register new user
  Future<bool> register(
    String email,
    String password,
    String nickname,
    String? phone,
  ) async {
    _isLoading = true;
    notifyListeners();

    try {
      final result = await _authService.register(
        email,
        password,
        nickname,
        phone,
      );
      await _saveAuthData(result);
      return true;
    } catch (e) {
      debugPrint('Registration error: $e');
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Send verification code
  Future<bool> sendVerificationCode(String phone) async {
    try {
      await _authService.sendVerificationCode(phone);
      return true;
    } catch (e) {
      debugPrint('Send code error: $e');
      return false;
    }
  }

  /// Save auth data to secure storage
  Future<void> _saveAuthData(Map<String, dynamic> result) async {
    _token = result['token'];
    _currentUser = result['user'];
    _tokenExpiry = result['expires_in'];
    
    await _storage.write(key: 'access_token', value: _token);
    await _storage.write(key: 'user_data', value: json.encode(_currentUser!.toJson()));
  }

  /// Logout and clear storage
  Future<void> logout() async {
    _currentUser = null;
    _token = null;
    _tokenExpiry = null;
    
    await _storage.delete(key: 'access_token');
    await _storage.delete(key: 'user_data');
    
    notifyListeners();
  }

  /// Refresh current user data
  Future<void> refreshUser() async {
    if (!isAuthenticated) return;
    
    try {
      final user = await _authService.getCurrentUser();
      _currentUser = user;
      await _storage.write(key: 'user_data', value: json.encode(user.toJson()));
      notifyListeners();
    } catch (e) {
      debugPrint('Refresh user error: $e');
    }
  }

  /// Check if token is expired
  bool get isTokenExpired {
    if (_tokenExpiry == null) return false;
    // Simple check - in production, check actual expiry timestamp
    return false;
  }
}
