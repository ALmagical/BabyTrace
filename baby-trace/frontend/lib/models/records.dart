import 'package:flutter/material.dart';

// ==========================================
// Weight Log Models
// ==========================================
class WeightLog {
  final String id;
  final String pregnancyId;
  final double weight;
  final String unit;
  final DateTime recordedAt;
  final String? notes;
  final DateTime createdAt;
  final DateTime? updatedAt;

  WeightLog({
    required this.id,
    required this.pregnancyId,
    required this.weight,
    required this.unit,
    required this.recordedAt,
    this.notes,
    required this.createdAt,
    this.updatedAt,
  });

  factory WeightLog.fromJson(Map<String, dynamic> json) {
    return WeightLog(
      id: json['id'] as String,
      pregnancyId: json['pregnancy_id'] as String,
      weight: (json['weight'] as num).toDouble(),
      unit: json['unit'] as String,
      recordedAt: DateTime.parse(json['recorded_at'] as String),
      notes: json['notes'] as String?,
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: json['updated_at'] != null ? DateTime.parse(json['updated_at'] as String) : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'pregnancy_id': pregnancyId,
      'weight': weight,
      'unit': unit,
      'recorded_at': recordedAt.toIso8601String(),
      'notes': notes,
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }

  double get weightInKg => unit == 'kg' ? weight : weight / 2;
}

class WeightStats {
  final int totalRecords;
  final double? firstWeight;
  final double? lastWeight;
  final double? totalGain;
  final double? weeklyGain;
  final double? averageWeeklyGain;
  final double? minWeight;
  final double? maxWeight;
  final Map<String, dynamic>? recommendedGainRange;
  final int? currentWeek;

  WeightStats({
    required this.totalRecords,
    this.firstWeight,
    this.lastWeight,
    this.totalGain,
    this.weeklyGain,
    this.averageWeeklyGain,
    this.minWeight,
    this.maxWeight,
    this.recommendedGainRange,
    this.currentWeek,
  });

  factory WeightStats.fromJson(Map<String, dynamic> json) {
    return WeightStats(
      totalRecords: json['total_records'] as int,
      firstWeight: json['first_weight']?.toDouble(),
      lastWeight: json['last_weight']?.toDouble(),
      totalGain: json['total_gain']?.toDouble(),
      weeklyGain: json['weekly_gain']?.toDouble(),
      averageWeeklyGain: json['average_weekly_gain']?.toDouble(),
      minWeight: json['min_weight']?.toDouble(),
      maxWeight: json['max_weight']?.toDouble(),
      recommendedGainRange: json['recommended_gain_range'] as Map<String, dynamic>?,
      currentWeek: json['current_week'] as int?,
    );
  }
}

// ==========================================
// Checkup Record Models
// ==========================================
class CheckupRecord {
  final String id;
  final String pregnancyId;
  final String checkupType;
  final String? hospital;
  final String? doctor;
  final int? gestationalWeek;
  final int? babyHeartbeat;
  final int? babyWeightEstimate;
  final double? fundalHeight;
  final String? bloodPressure;
  final Map<String, dynamic>? urineTest;
  final Map<String, dynamic>? bloodTest;
  final String? ultrasoundFindings;
  final Map<String, dynamic>? abnormalIndicators;
  final String? recommendations;
  final DateTime? nextCheckupDate;
  final List<String> reportImages;
  final DateTime recordedAt;
  final DateTime createdAt;
  final DateTime? updatedAt;

  CheckupRecord({
    required this.id,
    required this.pregnancyId,
    required this.checkupType,
    this.hospital,
    this.doctor,
    this.gestationalWeek,
    this.babyHeartbeat,
    this.babyWeightEstimate,
    this.fundalHeight,
    this.bloodPressure,
    this.urineTest,
    this.bloodTest,
    this.ultrasoundFindings,
    this.abnormalIndicators,
    this.recommendations,
    this.nextCheckupDate,
    this.reportImages = const [],
    required this.recordedAt,
    required this.createdAt,
    this.updatedAt,
  });

  factory CheckupRecord.fromJson(Map<String, dynamic> json) {
    return CheckupRecord(
      id: json['id'] as String,
      pregnancyId: json['pregnancy_id'] as String,
      checkupType: json['checkup_type'] as String,
      hospital: json['hospital'] as String?,
      doctor: json['doctor'] as String?,
      gestationalWeek: json['gestational_week'] as int?,
      babyHeartbeat: json['baby_heartbeat'] as int?,
      babyWeightEstimate: json['baby_weight_estimate'] as int?,
      fundalHeight: json['fundal_height']?.toDouble(),
      bloodPressure: json['blood_pressure'] as String?,
      urineTest: json['urine_test'] != null ? Map<String, dynamic>.from(json['urine_test']) : null,
      bloodTest: json['blood_test'] != null ? Map<String, dynamic>.from(json['blood_test']) : null,
      ultrasoundFindings: json['ultrasound_findings'] as String?,
      abnormalIndicators: json['abnormal_indicators'] != null ? Map<String, dynamic>.from(json['abnormal_indicators']) : null,
      recommendations: json['recommendations'] as String?,
      nextCheckupDate: json['next_checkup_date'] != null ? DateTime.parse(json['next_checkup_date'] as String) : null,
      reportImages: json['report_images'] != null 
          ? (json['report_images'] as List).map((e) => e as String).toList() 
          : [],
      recordedAt: DateTime.parse(json['recorded_at'] as String),
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: json['updated_at'] != null ? DateTime.parse(json['updated_at'] as String) : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'pregnancy_id': pregnancyId,
      'checkup_type': checkupType,
      'hospital': hospital,
      'doctor': doctor,
      'gestational_week': gestationalWeek,
      'baby_heartbeat': babyHeartbeat,
      'baby_weight_estimate': babyWeightEstimate,
      'fundal_height': fundalHeight,
      'blood_pressure': bloodPressure,
      'urine_test': urineTest,
      'blood_test': bloodTest,
      'ultrasound_findings': ultrasoundFindings,
      'abnormal_indicators': abnormalIndicators,
      'recommendations': recommendations,
      'next_checkup_date': nextCheckupDate?.toIso8601String(),
      'report_images': reportImages,
      'recorded_at': recordedAt.toIso8601String(),
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }
}

class CheckupTemplate {
  final String id;
  final String name;
  final String category;
  final String? description;
  final double? normalRangeMin;
  final double? normalRangeMax;
  final String? unit;
  final bool isCommon;
  final int sortOrder;

  CheckupTemplate({
    required this.id,
    required this.name,
    required this.category,
    this.description,
    this.normalRangeMin,
    this.normalRangeMax,
    this.unit,
    required this.isCommon,
    required this.sortOrder,
  });

  factory CheckupTemplate.fromJson(Map<String, dynamic> json) {
    return CheckupTemplate(
      id: json['id'] as String,
      name: json['name'] as String,
      category: json['category'] as String,
      description: json['description'] as String?,
      normalRangeMin: json['normal_range_min']?.toDouble(),
      normalRangeMax: json['normal_range_max']?.toDouble(),
      unit: json['unit'] as String?,
      isCommon: json['is_common'] as bool,
      sortOrder: json['sort_order'] as int,
    );
  }
}

// ==========================================
// Baby Kick Count Models
// ==========================================
class BabyKickCount {
  final String id;
  final String pregnancyId;
  final int kickCount;
  final int durationMinutes;
  final String sessionType;
  final DateTime startTime;
  final DateTime endTime;
  final String? notes;
  final DateTime createdAt;

  BabyKickCount({
    required this.id,
    required this.pregnancyId,
    required this.kickCount,
    required this.durationMinutes,
    required this.sessionType,
    required this.startTime,
    required this.endTime,
    this.notes,
    required this.createdAt,
  });

  factory BabyKickCount.fromJson(Map<String, dynamic> json) {
    return BabyKickCount(
      id: json['id'] as String,
      pregnancyId: json['pregnancy_id'] as String,
      kickCount: json['kick_count'] as int,
      durationMinutes: json['duration_minutes'] as int,
      sessionType: json['session_type'] as String,
      startTime: DateTime.parse(json['start_time'] as String),
      endTime: DateTime.parse(json['end_time'] as String),
      notes: json['notes'] as String?,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }

  double get kicksPerHour {
    if (durationMinutes == 0) return 0;
    return (kickCount / durationMinutes) * 60;
  }
}

class BabyKickStats {
  final int totalSessions;
  final int totalKicks;
  final double averageKicksPerHour;
  final double averageDailyKicks;
  final int last24hKicks;
  final double last7dAverage;
  final String trend;
  final String? warning;

  BabyKickStats({
    required this.totalSessions,
    required this.totalKicks,
    required this.averageKicksPerHour,
    required this.averageDailyKicks,
    required this.last24hKicks,
    required this.last7dAverage,
    required this.trend,
    this.warning,
  });

  factory BabyKickStats.fromJson(Map<String, dynamic> json) {
    return BabyKickStats(
      totalSessions: json['total_sessions'] as int,
      totalKicks: json['total_kicks'] as int,
      averageKicksPerHour: (json['average_kicks_per_hour'] as num).toDouble(),
      averageDailyKicks: (json['average_daily_kicks'] as num).toDouble(),
      last24hKicks: json['last_24h_kicks'] as int,
      last7dAverage: (json['last_7d_average'] as num).toDouble(),
      trend: json['trend'] as String,
      warning: json['warning'] as String?,
    );
  }
}

// ==========================================
// Contraction Record Models
// ==========================================
class ContractionRecord {
  final String id;
  final String pregnancyId;
  final DateTime startTime;
  final DateTime? endTime;
  final int? durationSeconds;
  final int? intensity;
  final int? intervalSeconds;
  final String? notes;
  final bool isActive;
  final DateTime createdAt;

  ContractionRecord({
    required this.id,
    required this.pregnancyId,
    required this.startTime,
    this.endTime,
    this.durationSeconds,
    this.intensity,
    this.intervalSeconds,
    this.notes,
    required this.isActive,
    required this.createdAt,
  });

  factory ContractionRecord.fromJson(Map<String, dynamic> json) {
    return ContractionRecord(
      id: json['id'] as String,
      pregnancyId: json['pregnancy_id'] as String,
      startTime: DateTime.parse(json['start_time'] as String),
      endTime: json['end_time'] != null ? DateTime.parse(json['end_time'] as String) : null,
      durationSeconds: json['duration_seconds'] as int?,
      intensity: json['intensity'] as int?,
      intervalSeconds: json['interval_seconds'] as int?,
      notes: json['notes'] as String?,
      isActive: json['is_active'] as bool,
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}

class ContractionStats {
  final int totalContractions;
  final int activeContractions;
  final double averageDurationSeconds;
  final double averageIntervalSeconds;
  final double averageIntensity;
  final bool regularPattern;
  final String? laborWarning;
  final int lastHourCount;
  final String? patternDescription;

  ContractionStats({
    required this.totalContractions,
    required this.activeContractions,
    required this.averageDurationSeconds,
    required this.averageIntervalSeconds,
    required this.averageIntensity,
    required this.regularPattern,
    this.laborWarning,
    required this.lastHourCount,
    this.patternDescription,
  });

  factory ContractionStats.fromJson(Map<String, dynamic> json) {
    return ContractionStats(
      totalContractions: json['total_contractions'] as int,
      activeContractions: json['active_contractions'] as int,
      averageDurationSeconds: (json['average_duration_seconds'] as num).toDouble(),
      averageIntervalSeconds: (json['average_interval_seconds'] as num).toDouble(),
      averageIntensity: (json['average_intensity'] as num).toDouble(),
      regularPattern: json['regular_pattern'] as bool,
      laborWarning: json['labor_warning'] as String?,
      lastHourCount: json['last_hour_count'] as int,
      patternDescription: json['pattern_description'] as String?,
    );
  }
}

// ==========================================
// Combined Health Stats
// ==========================================
class HealthStats {
  final WeightStats? weightStats;
  final BabyKickStats? kickStats;
  final ContractionStats? contractionStats;
  final DateTime? upcomingCheckup;
  final DateTime? lastCheckupDate;

  HealthStats({
    this.weightStats,
    this.kickStats,
    this.contractionStats,
    this.upcomingCheckup,
    this.lastCheckupDate,
  });

  factory HealthStats.fromJson(Map<String, dynamic> json) {
    return HealthStats(
      weightStats: json['weight_stats'] != null ? WeightStats.fromJson(json['weight_stats']) : null,
      kickStats: json['kick_stats'] != null ? BabyKickStats.fromJson(json['kick_stats']) : null,
      contractionStats: json['contraction_stats'] != null ? ContractionStats.fromJson(json['contraction_stats']) : null,
      upcomingCheckup: json['upcoming_checkup'] != null ? DateTime.parse(json['upcoming_checkup'] as String) : null,
      lastCheckupDate: json['last_checkup_date'] != null ? DateTime.parse(json['last_checkup_date'] as String) : null,
    );
  }
}
