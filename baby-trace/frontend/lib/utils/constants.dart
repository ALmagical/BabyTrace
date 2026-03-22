class AppConstants {
  // API
  static const String apiBaseUrl = 'http://localhost:8000/api/v1';
  
  // Storage keys
  static const String tokenKey = 'auth_token';
  static const String userKey = 'current_user';
  
  // Date formats
  static const String dateFormat = 'yyyy-MM-dd';
  static const String dateTimeFormat = 'yyyy-MM-dd HH:mm:ss';
  
  // Pregnancy
  static const int fullTermWeeks = 40;
  static const int minPregnancyWeek = 0;
  static const int maxPregnancyWeek = 42;
}
