class Helpers {
  /// Calculate pregnancy week from start date
  static int calculatePregnancyWeek(DateTime startDate) {
    final daysElapsed = DateTime.now().difference(startDate).inDays;
    return (daysElapsed / 7).floor() + 1;
  }

  /// Calculate due date from last period date
  static DateTime calculateDueDate(DateTime lastPeriodDate) {
    return lastPeriodDate.add(const Duration(days: 280));
  }

  /// Format weight with unit
  static String formatWeight(double weight) {
    return '${weight.toStringAsFixed(1)}kg';
  }

  /// Get pregnancy stage name
  static String getPregnancyStage(int week) {
    if (week < 13) {
      return '孕早期';
    } else if (week < 28) {
      return '孕中期';
    } else {
      return '孕晚期';
    }
  }

  /// Validate email format
  static bool isValidEmail(String email) {
    return RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$').hasMatch(email);
  }
}
