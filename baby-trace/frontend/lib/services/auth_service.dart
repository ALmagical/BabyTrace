import 'api_client.dart';
import '../models/user.dart';

class AuthService {
  final ApiClient _client = ApiClient();

  /// Login with email and password
  Future<Map<String, dynamic>> login(String email, String password) async {
    final response = await _client.post('/users/login', data: {
      'email': email,
      'password': password,
    });

    return {
      'token': response.data['access_token'],
      'expires_in': response.data['expires_in'] ?? 1800,
      'user': User.fromJson(response.data['user'] ?? {}),
    };
  }

  /// Login with phone and verification code
  Future<Map<String, dynamic>> loginWithSms(String phone, String code) async {
    final response = await _client.post('/users/login/phone', data: {
      'phone': phone,
      'verification_code': code,
    });

    return {
      'token': response.data['access_token'],
      'expires_in': response.data['expires_in'] ?? 1800,
      'user': User.fromJson(response.data['user'] ?? {}),
    };
  }

  /// Register new user
  Future<Map<String, dynamic>> register(
    String email,
    String password,
    String nickname,
    String? phone,
  ) async {
    final response = await _client.post('/users/register', data: {
      'email': email,
      'password': password,
      'nickname': nickname,
      if (phone != null) 'phone': phone,
    });

    return {
      'token': response.data['access_token'] ?? '',
      'expires_in': response.data['expires_in'] ?? 1800,
      'user': User.fromJson(response.data),
    };
  }

  /// Send verification code to phone
  Future<Map<String, dynamic>> sendVerificationCode(String phone) async {
    final response = await _client.post('/users/verification-code', data: {
      'phone': phone,
    });

    return {
      'message': response.data['message'],
      'expires_in': response.data['expires_in'],
    };
  }

  /// Get current user info
  Future<User> getCurrentUser() async {
    final response = await _client.get('/users/me');
    return User.fromJson(response.data);
  }

  /// Update user profile
  Future<User> updateProfile({
    String? nickname,
    String? avatarUrl,
  }) async {
    final response = await _client.put(
      '/users/me',
      queryParameters: {
        if (nickname != null) 'nickname': nickname,
        if (avatarUrl != null) 'avatar_url': avatarUrl,
      },
    );
    return User.fromJson(response.data);
  }
}
