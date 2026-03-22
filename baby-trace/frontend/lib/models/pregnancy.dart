class Pregnancy {
  final String id;
  final String userId;
  final DateTime dueDate;
  final DateTime lastPeriodDate;
  final int currentWeek;
  final int currentDay;
  final String pregnancyStage;
  final int daysUntilDue;
  final String status;
  final String? babyName;
  final DateTime createdAt;
  final DateTime? updatedAt;

  Pregnancy({
    required this.id,
    required this.userId,
    required this.dueDate,
    required this.lastPeriodDate,
    required this.currentWeek,
    required this.currentDay,
    required this.pregnancyStage,
    required this.daysUntilDue,
    required this.status,
    this.babyName,
    required this.createdAt,
    this.updatedAt,
  });

  factory Pregnancy.fromJson(Map<String, dynamic> json) {
    return Pregnancy(
      id: json['id'],
      userId: json['user_id'],
      dueDate: DateTime.parse(json['due_date']),
      lastPeriodDate: DateTime.parse(json['last_period_date']),
      currentWeek: json['current_week'],
      currentDay: json['current_day'] ?? 0,
      pregnancyStage: json['pregnancy_stage'] ?? 'early',
      daysUntilDue: json['days_until_due'] ?? 0,
      status: json['status'],
      babyName: json['baby_name'],
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: json['updated_at'] != null 
          ? DateTime.parse(json['updated_at']) 
          : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'user_id': userId,
      'due_date': dueDate.toIso8601String(),
      'last_period_date': lastPeriodDate.toIso8601String(),
      'current_week': currentWeek,
      'current_day': currentDay,
      'pregnancy_stage': pregnancyStage,
      'days_until_due': daysUntilDue,
      'status': status,
      'baby_name': babyName,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }

  /// Get pregnancy stage name in Chinese
  String get stageName {
    switch (pregnancyStage) {
      case 'early':
        return '孕早期';
      case 'middle':
        return '孕中期';
      case 'late':
        return '孕晚期';
      default:
        return '未知';
    }
  }

  /// Get formatted due date countdown
  String get dueDateCountdown {
    if (daysUntilDue > 0) {
      return '距离预产期还有 $daysUntilDue 天';
    } else if (daysUntilDue == 0) {
      return '今天是预产期！';
    } else {
      return '已超过预产期 ${-daysUntilDue} 天';
    }
  }
}
