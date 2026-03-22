import 'dart:convert';
import 'package:http/http.dart' as http;
import 'api_client.dart';
import '../models/records.dart';

class RecordsService {
  final ApiClient _apiClient;

  RecordsService(this._apiClient);

  // ==========================================
  // Weight Logs
  // ==========================================
  Future<List<WeightLog>> getWeightLogs(
    String pregnancyId, {
    DateTime? startDate,
    DateTime? endDate,
  }) async {
    final params = <String, String>{'pregnancy_id': pregnancyId};
    if (startDate != null) {
      params['start_date'] = _formatDate(startDate);
    }
    if (endDate != null) {
      params['end_date'] = _formatDate(endDate);
    }

    final response = await _apiClient.get('/records/weight', queryParameters: params);
    final data = json.decode(response.body) as List;
    return data.map((json) => WeightLog.fromJson(json)).toList();
  }

  Future<WeightStats> getWeightStats(String pregnancyId) async {
    final response = await _apiClient.get(
      '/records/weight/stats',
      queryParameters: {'pregnancy_id': pregnancyId},
    );
    final data = json.decode(response.body) as Map<String, dynamic>;
    return WeightStats.fromJson(data);
  }

  Future<WeightLog> createWeightLog({
    required String pregnancyId,
    required double weight,
    required String unit,
    required DateTime recordedAt,
    String? notes,
  }) async {
    final response = await _apiClient.post('/records/weight', body: {
      'pregnancy_id': pregnancyId,
      'weight': weight,
      'unit': unit,
      'recorded_at': _formatDate(recordedAt),
      if (notes != null) 'notes': notes,
    });
    final data = json.decode(response.body) as Map<String, dynamic>;
    return WeightLog.fromJson(data);
  }

  Future<WeightLog> updateWeightLog(String logId, {
    double? weight,
    String? unit,
    String? notes,
  }) async {
    final body = <String, dynamic>{};
    if (weight != null) body['weight'] = weight;
    if (unit != null) body['unit'] = unit;
    if (notes != null) body['notes'] = notes;

    final response = await _apiClient.put('/records/weight/$logId', body: body);
    final data = json.decode(response.body) as Map<String, dynamic>;
    return WeightLog.fromJson(data);
  }

  Future<void> deleteWeightLog(String logId) async {
    await _apiClient.delete('/records/weight/$logId');
  }

  // ==========================================
  // Checkup Records
  // ==========================================
  Future<List<CheckupRecord>> getCheckupRecords(String pregnancyId) async {
    final response = await _apiClient.get(
      '/records/checkup',
      queryParameters: {'pregnancy_id': pregnancyId},
    );
    final data = json.decode(response.body) as List;
    return data.map((json) => CheckupRecord.fromJson(json)).toList();
  }

  Future<CheckupRecord> getCheckupRecord(String recordId) async {
    final response = await _apiClient.get('/records/checkup/$recordId');
    final data = json.decode(response.body) as Map<String, dynamic>;
    return CheckupRecord.fromJson(data);
  }

  Future<CheckupRecord> createCheckupRecord({
    required String pregnancyId,
    required String checkupType,
    DateTime? recordedAt,
    String? hospital,
    String? doctor,
    int? gestationalWeek,
    int? babyHeartbeat,
    int? babyWeightEstimate,
    double? fundalHeight,
    String? bloodPressure,
    Map<String, dynamic>? urineTest,
    Map<String, dynamic>? bloodTest,
    String? ultrasoundFindings,
    Map<String, dynamic>? abnormalIndicators,
    String? recommendations,
    DateTime? nextCheckupDate,
    List<String>? reportImages,
  }) async {
    final response = await _apiClient.post('/records/checkup', body: {
      'pregnancy_id': pregnancyId,
      'checkup_type': checkupType,
      if (recordedAt != null) 'recorded_at': _formatDate(recordedAt),
      if (hospital != null) 'hospital': hospital,
      if (doctor != null) 'doctor': doctor,
      if (gestationalWeek != null) 'gestational_week': gestationalWeek,
      if (babyHeartbeat != null) 'baby_heartbeat': babyHeartbeat,
      if (babyWeightEstimate != null) 'baby_weight_estimate': babyWeightEstimate,
      if (fundalHeight != null) 'fundal_height': fundalHeight,
      if (bloodPressure != null) 'blood_pressure': bloodPressure,
      if (urineTest != null) 'urine_test': urineTest,
      if (bloodTest != null) 'blood_test': bloodTest,
      if (ultrasoundFindings != null) 'ultrasound_findings': ultrasoundFindings,
      if (abnormalIndicators != null) 'abnormal_indicators': abnormalIndicators,
      if (recommendations != null) 'recommendations': recommendations,
      if (nextCheckupDate != null) 'next_checkup_date': _formatDate(nextCheckupDate),
      if (reportImages != null) 'report_images': reportImages,
    });
    final data = json.decode(response.body) as Map<String, dynamic>;
    return CheckupRecord.fromJson(data);
  }

  Future<CheckupRecord> updateCheckupRecord(String recordId, {
    String? checkupType,
    String? hospital,
    String? doctor,
    int? gestationalWeek,
    int? babyHeartbeat,
    int? babyWeightEstimate,
    double? fundalHeight,
    String? bloodPressure,
    Map<String, dynamic>? urineTest,
    Map<String, dynamic>? bloodTest,
    String? ultrasoundFindings,
    Map<String, dynamic>? abnormalIndicators,
    String? recommendations,
    DateTime? nextCheckupDate,
    List<String>? reportImages,
  }) async {
    final body = <String, dynamic>{};
    if (checkupType != null) body['checkup_type'] = checkupType;
    if (hospital != null) body['hospital'] = hospital;
    if (doctor != null) body['doctor'] = doctor;
    if (gestationalWeek != null) body['gestational_week'] = gestationalWeek;
    if (babyHeartbeat != null) body['baby_heartbeat'] = babyHeartbeat;
    if (babyWeightEstimate != null) body['baby_weight_estimate'] = babyWeightEstimate;
    if (fundalHeight != null) body['fundal_height'] = fundalHeight;
    if (bloodPressure != null) body['blood_pressure'] = bloodPressure;
    if (urineTest != null) body['urine_test'] = urineTest;
    if (bloodTest != null) body['blood_test'] = bloodTest;
    if (ultrasoundFindings != null) body['ultrasound_findings'] = ultrasoundFindings;
    if (abnormalIndicators != null) body['abnormal_indicators'] = abnormalIndicators;
    if (recommendations != null) body['recommendations'] = recommendations;
    if (nextCheckupDate != null) body['next_checkup_date'] = _formatDate(nextCheckupDate);
    if (reportImages != null) body['report_images'] = reportImages;

    final response = await _apiClient.put('/records/checkup/$recordId', body: body);
    final data = json.decode(response.body) as Map<String, dynamic>;
    return CheckupRecord.fromJson(data);
  }

  Future<void> deleteCheckupRecord(String recordId) async {
    await _apiClient.delete('/records/checkup/$recordId');
  }

  Future<List<CheckupTemplate>> getCheckupTemplates({
    String? category,
    bool commonOnly = true,
  }) async {
    final params = <String, String>{'common_only': commonOnly.toString()};
    if (category != null) {
      params['category'] = category;
    }

    final response = await _apiClient.get('/records/checkup/templates', queryParameters: params);
    final data = json.decode(response.body) as List;
    return data.map((json) => CheckupTemplate.fromJson(json)).toList();
  }

  // ==========================================
  // Baby Kick Counts
  // ==========================================
  Future<List<BabyKickCount>> getBabyKickCounts(
    String pregnancyId, {
    DateTime? startDate,
    DateTime? endDate,
  }) async {
    final params = <String, String>{'pregnancy_id': pregnancyId};
    if (startDate != null) {
      params['start_date'] = _formatDate(startDate);
    }
    if (endDate != null) {
      params['end_date'] = _formatDate(endDate);
    }

    final response = await _apiClient.get('/records/baby-kick', queryParameters: params);
    final data = json.decode(response.body) as List;
    return data.map((json) => BabyKickCount.fromJson(json)).toList();
  }

  Future<BabyKickStats> getBabyKickStats(String pregnancyId) async {
    final response = await _apiClient.get(
      '/records/baby-kick/stats',
      queryParameters: {'pregnancy_id': pregnancyId},
    );
    final data = json.decode(response.body) as Map<String, dynamic>;
    return BabyKickStats.fromJson(data);
  }

  Future<BabyKickCount> createBabyKickCount({
    required String pregnancyId,
    required int kickCount,
    required int durationMinutes,
    required DateTime startTime,
    required DateTime endTime,
    String? notes,
    String sessionType = 'manual',
  }) async {
    final response = await _apiClient.post('/records/baby-kick', body: {
      'pregnancy_id': pregnancyId,
      'kick_count': kickCount,
      'duration_minutes': durationMinutes,
      'session_type': sessionType,
      'start_time': startTime.toIso8601String(),
      'end_time': endTime.toIso8601String(),
      if (notes != null) 'notes': notes,
    });
    final data = json.decode(response.body) as Map<String, dynamic>;
    return BabyKickCount.fromJson(data);
  }

  // ==========================================
  // Contraction Records
  // ==========================================
  Future<List<ContractionRecord>> getContractionRecords(
    String pregnancyId, {
    bool activeOnly = false,
  }) async {
    final response = await _apiClient.get(
      '/records/contraction',
      queryParameters: {
        'pregnancy_id': pregnancyId,
        'active_only': activeOnly.toString(),
      },
    );
    final data = json.decode(response.body) as List;
    return data.map((json) => ContractionRecord.fromJson(json)).toList();
  }

  Future<ContractionStats> getContractionStats(String pregnancyId) async {
    final response = await _apiClient.get(
      '/records/contraction/stats',
      queryParameters: {'pregnancy_id': pregnancyId},
    );
    final data = json.decode(response.body) as Map<String, dynamic>;
    return ContractionStats.fromJson(data);
  }

  Future<ContractionRecord> createContraction({
    required String pregnancyId,
    required DateTime startTime,
    DateTime? endTime,
    int? durationSeconds,
    int? intensity,
    int? intervalSeconds,
    String? notes,
    bool isActive = false,
  }) async {
    final response = await _apiClient.post('/records/contraction', body: {
      'pregnancy_id': pregnancyId,
      'start_time': startTime.toIso8601String(),
      if (endTime != null) 'end_time': endTime.toIso8601String(),
      if (durationSeconds != null) 'duration_seconds': durationSeconds,
      if (intensity != null) 'intensity': intensity,
      if (intervalSeconds != null) 'interval_seconds': intervalSeconds,
      if (notes != null) 'notes': notes,
      'is_active': isActive,
    });
    final data = json.decode(response.body) as Map<String, dynamic>;
    return ContractionRecord.fromJson(data);
  }

  Future<ContractionRecord> updateContraction(String recordId, {
    DateTime? endTime,
    int? durationSeconds,
    int? intensity,
    int? intervalSeconds,
    String? notes,
    bool? isActive,
  }) async {
    final body = <String, dynamic>{};
    if (endTime != null) body['end_time'] = endTime.toIso8601String();
    if (durationSeconds != null) body['duration_seconds'] = durationSeconds;
    if (intensity != null) body['intensity'] = intensity;
    if (intervalSeconds != null) body['interval_seconds'] = intervalSeconds;
    if (notes != null) body['notes'] = notes;
    if (isActive != null) body['is_active'] = isActive;

    final response = await _apiClient.put('/records/contraction/$recordId', body: body);
    final data = json.decode(response.body) as Map<String, dynamic>;
    return ContractionRecord.fromJson(data);
  }

  Future<void> deleteContraction(String recordId) async {
    await _apiClient.delete('/records/contraction/$recordId');
  }

  // ==========================================
  // Health Stats
  // ==========================================
  Future<HealthStats> getHealthStats(String pregnancyId) async {
    final response = await _apiClient.get(
      '/records/stats',
      queryParameters: {'pregnancy_id': pregnancyId},
    );
    final data = json.decode(response.body) as Map<String, dynamic>;
    return HealthStats.fromJson(data);
  }

  // ==========================================
  // Helpers
  // ==========================================
  String _formatDate(DateTime date) {
    return '${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}';
  }
}
