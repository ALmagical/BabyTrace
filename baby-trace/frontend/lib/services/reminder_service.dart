/// Reminder API Service
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/reminder.dart';
import '../models/checkup_plan.dart';
import 'api_service.dart';

class ReminderService {
  final ApiService _apiService = ApiService();

  /// Get all reminders for the current user
  Future<ReminderListResponse> getReminders({
    String? status,
    String? reminderType,
    String? pregnancyId,
    DateTime? startDate,
    DateTime? endDate,
    int limit = 100,
    int offset = 0,
  }) async {
    final queryParams = <String, String>{
      'limit': limit.toString(),
      'offset': offset.toString(),
    };

    if (status != null) queryParams['status'] = status;
    if (reminderType != null) queryParams['reminder_type'] = reminderType;
    if (pregnancyId != null) queryParams['pregnancy_id'] = pregnancyId;
    if (startDate != null) queryParams['start_date'] = startDate.toIso8601String();
    if (endDate != null) queryParams['end_date'] = endDate.toIso8601String();

    final response = await _apiService.get('/api/v1/reminders', queryParams: queryParams);
    return ReminderListResponse.fromJson(jsonDecode(response));
  }

  /// Get a specific reminder by ID
  Future<Reminder> getReminder(String reminderId) async {
    final response = await _apiService.get('/api/v1/reminders/$reminderId');
    return Reminder.fromJson(jsonDecode(response));
  }

  /// Create a new reminder
  Future<Reminder> createReminder({
    required String reminderType,
    required String title,
    required DateTime scheduledAt,
    String? description,
    String? repeatRule,
    Map<String, dynamic>? repeatConfig,
    String? pregnancyId,
  }) async {
    final body = {
      'reminder_type': reminderType,
      'title': title,
      'scheduled_at': scheduledAt.toIso8601String(),
      if (description != null) 'description': description,
      if (repeatRule != null) 'repeat_rule': repeatRule,
      if (repeatConfig != null) 'repeat_config': repeatConfig,
      if (pregnancyId != null) 'pregnancy_id': pregnancyId,
    };

    final response = await _apiService.post('/api/v1/reminders', body: body);
    return Reminder.fromJson(jsonDecode(response));
  }

  /// Update a reminder
  Future<Reminder> updateReminder(
    String reminderId, {
    String? title,
    String? description,
    DateTime? scheduledAt,
    String? repeatRule,
    Map<String, dynamic>? repeatConfig,
    String? status,
  }) async {
    final body = <String, dynamic>{};

    if (title != null) body['title'] = title;
    if (description != null) body['description'] = description;
    if (scheduledAt != null) body['scheduled_at'] = scheduledAt.toIso8601String();
    if (repeatRule != null) body['repeat_rule'] = repeatRule;
    if (repeatConfig != null) body['repeat_config'] = repeatConfig;
    if (status != null) body['status'] = status;

    final response = await _apiService.put('/api/v1/reminders/$reminderId', body: body);
    return Reminder.fromJson(jsonDecode(response));
  }

  /// Delete a reminder
  Future<void> deleteReminder(String reminderId) async {
    await _apiService.delete('/api/v1/reminders/$reminderId');
  }

  /// Mark a reminder as read
  Future<Reminder> markAsRead(String reminderId) async {
    final response = await _apiService.post('/api/v1/reminders/$reminderId/mark-read');
    return Reminder.fromJson(jsonDecode(response));
  }

  /// Mark a reminder as completed
  Future<Reminder> markAsCompleted(String reminderId) async {
    final response = await _apiService.post('/api/v1/reminders/$reminderId/complete');
    return Reminder.fromJson(jsonDecode(response));
  }

  /// Mark a reminder as skipped
  Future<Reminder> markAsSkipped(String reminderId, {String? reason}) async {
    final queryParams = <String, String>{};
    if (reason != null) queryParams['reason'] = reason;

    final response = await _apiService.post(
      '/api/v1/reminders/$reminderId/skip',
      queryParams: queryParams,
    );
    return Reminder.fromJson(jsonDecode(response));
  }

  /// Auto-generate reminders for a pregnancy
  Future<List<Reminder>> autoGenerateReminders({
    required String pregnancyId,
    bool generateCheckup = true,
    bool generateMedication = true,
    bool generateKickCount = true,
  }) async {
    final body = {
      'pregnancy_id': pregnancyId,
      'generate_checkup': generateCheckup,
      'generate_medication': generateMedication,
      'generate_kick_count': generateKickCount,
    };

    final response = await _apiService.post('/api/v1/reminders/auto-generate', body: body);
    final List<dynamic> remindersJson = jsonDecode(response);
    return remindersJson.map((r) => Reminder.fromJson(r)).toList();
  }

  /// Generate checkup plan for a pregnancy
  Future<List<CheckupPlan>> generateCheckupPlan({
    required String pregnancyId,
    required DateTime dueDate,
  }) async {
    final body = {
      'pregnancy_id': pregnancyId,
      'due_date': dueDate.toIso8601String().split('T').first,
    };

    final response = await _apiService.post('/api/v1/reminders/checkup-plans/generate', body: body);
    final List<dynamic> plansJson = jsonDecode(response);
    return plansJson.map((p) => CheckupPlan.fromJson(p)).toList();
  }

  /// Get checkup plans for a pregnancy
  Future<CheckupPlanListResponse> getCheckupPlans({
    required String pregnancyId,
    String? status,
  }) async {
    final queryParams = {
      'pregnancy_id': pregnancyId,
      if (status != null) 'status': status,
    };

    final response = await _apiService.get('/api/v1/reminders/checkup-plans', queryParams: queryParams);
    return CheckupPlanListResponse.fromJson(jsonDecode(response));
  }

  /// Get a specific checkup plan
  Future<CheckupPlan> getCheckupPlan(String planId) async {
    final response = await _apiService.get('/api/v1/reminders/checkup-plans/$planId');
    return CheckupPlan.fromJson(jsonDecode(response));
  }

  /// Update a checkup plan
  Future<CheckupPlan> updateCheckupPlan(
    String planId, {
    int? gestationalWeek,
    String? checkupType,
    String? description,
    DateTime? recommendedDate,
    DateTime? actualDate,
    DateTime? appointmentTime,
    String? hospital,
    String? doctor,
    String? status,
    String? notes,
    String? checkupRecordId,
    bool? isMandatory,
  }) async {
    final body = <String, dynamic>{};

    if (gestationalWeek != null) body['gestational_week'] = gestationalWeek;
    if (checkupType != null) body['checkup_type'] = checkupType;
    if (description != null) body['description'] = description;
    if (recommendedDate != null) body['recommended_date'] = recommendedDate.toIso8601String();
    if (actualDate != null) body['actual_date'] = actualDate.toIso8601String();
    if (appointmentTime != null) body['appointment_time'] = appointmentTime.toIso8601String();
    if (hospital != null) body['hospital'] = hospital;
    if (doctor != null) body['doctor'] = doctor;
    if (status != null) body['status'] = status;
    if (notes != null) body['notes'] = notes;
    if (checkupRecordId != null) body['checkup_record_id'] = checkupRecordId;
    if (isMandatory != null) body['is_mandatory'] = isMandatory;

    final response = await _apiService.put('/api/v1/reminders/checkup-plans/$planId', body: body);
    return CheckupPlan.fromJson(jsonDecode(response));
  }

  /// Get checkup plan templates
  Future<List<CheckupPlanTemplate>> getCheckupTemplates() async {
    final response = await _apiService.get('/api/v1/reminders/templates/checkup');
    final List<dynamic> templatesJson = jsonDecode(response);
    return templatesJson.map((t) => CheckupPlanTemplate.fromJson(t)).toList();
  }

  /// Get medication templates
  Future<List<Map<String, dynamic>>> getMedicationTemplates({int? gestationalWeek}) async {
    final queryParams = <String, String>{};
    if (gestationalWeek != null) queryParams['gestational_week'] = gestationalWeek.toString();

    final response = await _apiService.get(
      '/api/v1/reminders/templates/medication',
      queryParams: queryParams,
    );
    return List<Map<String, dynamic>>.from(jsonDecode(response));
  }
}
