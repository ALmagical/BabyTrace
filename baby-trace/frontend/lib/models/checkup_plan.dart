/// Checkup Plan Model
import 'package:intl/intl.dart';

enum CheckupPlanStatus {
  planned,
  scheduled,
  completed,
  skipped,
}

class CheckupPlan {
  final String id;
  final String pregnancyId;
  final int gestationalWeek;
  final String checkupType;
  final String? description;
  final DateTime? recommendedDate;
  final DateTime? actualDate;
  final DateTime? appointmentTime;
  final String? hospital;
  final String? doctor;
  final CheckupPlanStatus status;
  final String? notes;
  final String? checkupRecordId;
  final bool isMandatory;
  final DateTime createdAt;
  final DateTime? updatedAt;

  CheckupPlan({
    required this.id,
    required this.pregnancyId,
    required this.gestationalWeek,
    required this.checkupType,
    this.description,
    this.recommendedDate,
    this.actualDate,
    this.appointmentTime,
    this.hospital,
    this.doctor,
    required this.status,
    this.notes,
    this.checkupRecordId,
    required this.isMandatory,
    required this.createdAt,
    this.updatedAt,
  });

  factory CheckupPlan.fromJson(Map<String, dynamic> json) {
    return CheckupPlan(
      id: json['id'],
      pregnancyId: json['pregnancy_id'],
      gestationalWeek: json['gestational_week'],
      checkupType: json['checkup_type'],
      description: json['description'],
      recommendedDate: json['recommended_date'] != null
          ? DateTime.parse(json['recommended_date'])
          : null,
      actualDate:
          json['actual_date'] != null ? DateTime.parse(json['actual_date']) : null,
      appointmentTime: json['appointment_time'] != null
          ? DateTime.parse(json['appointment_time'])
          : null,
      hospital: json['hospital'],
      doctor: json['doctor'],
      status: CheckupPlanStatus.values.firstWhere(
        (e) => e.name == json['status'],
        orElse: () => CheckupPlanStatus.planned,
      ),
      notes: json['notes'],
      checkupRecordId: json['checkup_record_id'],
      isMandatory: json['is_mandatory'] ?? true,
      createdAt: DateTime.parse(json['created_at']),
      updatedAt: json['updated_at'] != null
          ? DateTime.parse(json['updated_at'])
          : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'pregnancy_id': pregnancyId,
      'gestational_week': gestationalWeek,
      'checkup_type': checkupType,
      'description': description,
      'recommended_date': recommendedDate?.toIso8601String(),
      'actual_date': actualDate?.toIso8601String(),
      'appointment_time': appointmentTime?.toIso8601String(),
      'hospital': hospital,
      'doctor': doctor,
      'status': status.name,
      'notes': notes,
      'checkup_record_id': checkupRecordId,
      'is_mandatory': isMandatory,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }

  String get formattedDate {
    if (recommendedDate == null) return '';
    return DateFormat('yyyy-MM-dd').format(recommendedDate!);
  }

  String get statusText {
    switch (status) {
      case CheckupPlanStatus.planned:
        return '待安排';
      case CheckupPlanStatus.scheduled:
        return '已预约';
      case CheckupPlanStatus.completed:
        return '已完成';
      case CheckupPlanStatus.skipped:
        return '已跳过';
    }
  }

  bool get isOverdue {
    if (recommendedDate == null) return false;
    return recommendedDate!.isBefore(DateTime.now()) &&
        status == CheckupPlanStatus.planned;
  }
}

class CheckupPlanTemplate {
  final String id;
  final int gestationalWeekStart;
  final int gestationalWeekEnd;
  final String checkupType;
  final String title;
  final String? description;
  final List<String>? preparationItems;
  final bool isMandatory;
  final int priority;

  CheckupPlanTemplate({
    required this.id,
    required this.gestationalWeekStart,
    required this.gestationalWeekEnd,
    required this.checkupType,
    required this.title,
    this.description,
    this.preparationItems,
    required this.isMandatory,
    required this.priority,
  });

  factory CheckupPlanTemplate.fromJson(Map<String, dynamic> json) {
    final prepItems = json['preparation_items'];
    List<String>? items;
    if (prepItems is String) {
      try {
        // Parse JSON string if it's a string
        import 'dart:convert';
        items = List<String>.from(jsonDecode(prepItems));
      } catch (e) {
        items = null;
      }
    } else if (prepItems is List) {
      items = List<String>.from(prepItems);
    }

    return CheckupPlanTemplate(
      id: json['id'],
      gestationalWeekStart: json['gestational_week_start'],
      gestationalWeekEnd: json['gestational_week_end'],
      checkupType: json['checkup_type'],
      title: json['title'],
      description: json['description'],
      preparationItems: items,
      isMandatory: json['is_mandatory'] ?? true,
      priority: json['priority'] ?? 1,
    );
  }

  String get weekRange => '孕${gestationalWeekStart}-${gestationalWeekEnd}周';
}

class CheckupPlanListResponse {
  final List<CheckupPlan> plans;
  final int total;
  final int completedCount;
  final int upcomingCount;

  CheckupPlanListResponse({
    required this.plans,
    required this.total,
    required this.completedCount,
    required this.upcomingCount,
  });

  factory CheckupPlanListResponse.fromJson(Map<String, dynamic> json) {
    final plansJson = json['plans'] as List;
    final plans = plansJson.map((p) => CheckupPlan.fromJson(p)).toList();

    return CheckupPlanListResponse(
      plans: plans,
      total: json['total'] ?? plans.length,
      completedCount: json['completed_count'] ?? 0,
      upcomingCount: json['upcoming_count'] ?? 0,
    );
  }
}
