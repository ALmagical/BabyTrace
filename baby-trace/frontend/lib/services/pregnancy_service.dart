import 'api_client.dart';
import '../models/pregnancy.dart';
import '../models/milestone.dart';

class PregnancyService {
  final ApiClient _client = ApiClient();

  /// Get all pregnancies for current user
  Future<List<Pregnancy>> getPregnancies() async {
    final response = await _client.get('/pregnancies');
    return (response.data as List)
        .map((json) => Pregnancy.fromJson(json))
        .toList();
  }

  /// Create a new pregnancy record
  Future<Pregnancy> createPregnancy({
    required DateTime lastPeriodDate,
    String? babyName,
  }) async {
    final response = await _client.post('/pregnancies', data: {
      'last_period_date': lastPeriodDate.toIso8601String().split('T').first,
      'baby_name': babyName,
    });

    return Pregnancy.fromJson(response.data);
  }

  /// Get pregnancy details by ID
  Future<Pregnancy> getPregnancy(String id) async {
    final response = await _client.get('/pregnancies/$id');
    return Pregnancy.fromJson(response.data);
  }

  /// Update pregnancy record
  Future<Pregnancy> updatePregnancy(
    String id, {
    String? babyName,
    String? status,
  }) async {
    final response = await _client.put(
      '/pregnancies/$id',
      data: {
        if (babyName != null) 'baby_name': babyName,
        if (status != null) 'status': status,
      },
    );
    return Pregnancy.fromJson(response.data);
  }

  /// Delete pregnancy record
  Future<void> deletePregnancy(String id) async {
    await _client.delete('/pregnancies/$id');
  }

  /// Get milestone for current pregnancy week
  Future<PregnancyMilestone> getMilestone(String pregnancyId) async {
    final response = await _client.get('/pregnancies/$pregnancyId/milestone');
    return PregnancyMilestone.fromJson(response.data);
  }

  /// Get milestone by specific week
  Future<PregnancyMilestone> getMilestoneByWeek(int week) async {
    final response = await _client.get('/pregnancies/milestones/$week');
    return PregnancyMilestone.fromJson(response.data);
  }

  /// Get pregnancy stage information
  Future<Map<String, dynamic>> getStageInfo(String stage) async {
    final response = await _client.get('/pregnancies/stages/$stage');
    return response.data;
  }
}
