import 'package:flutter/foundation.dart';
import '../models/pregnancy.dart';
import '../models/milestone.dart';
import '../services/pregnancy_service.dart';

class PregnancyProvider extends ChangeNotifier {
  final PregnancyService _service = PregnancyService();

  List<Pregnancy> _pregnancies = [];
  Pregnancy? _currentPregnancy;
  PregnancyMilestone? _currentMilestone;
  bool _isLoading = false;
  String? _error;

  List<Pregnancy> get pregnancies => _pregnancies;
  Pregnancy? get currentPregnancy => _currentPregnancy;
  PregnancyMilestone? get currentMilestone => _currentMilestone;
  bool get isLoading => _isLoading;
  String? get error => _error;

  /// Load all pregnancies for current user
  Future<void> loadPregnancies() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _pregnancies = await _service.getPregnancies();
      if (_pregnancies.isNotEmpty) {
        _currentPregnancy = _pregnancies.first;
      }
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Create a new pregnancy
  Future<Pregnancy> createPregnancy({
    required DateTime lastPeriodDate,
    String? babyName,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final pregnancy = await _service.createPregnancy(
        lastPeriodDate: lastPeriodDate,
        babyName: babyName,
      );
      _pregnancies.insert(0, pregnancy);
      _currentPregnancy = pregnancy;
      return pregnancy;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Get pregnancy by ID
  Future<Pregnancy> getPregnancy(String id) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final pregnancy = await _service.getPregnancy(id);
      return pregnancy;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Update pregnancy
  Future<Pregnancy> updatePregnancy(
    String id, {
    String? babyName,
    String? status,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final pregnancy = await _service.updatePregnancy(
        id,
        babyName: babyName,
        status: status,
      );
      
      final index = _pregnancies.indexWhere((p) => p.id == id);
      if (index != -1) {
        _pregnancies[index] = pregnancy;
      }
      
      if (_currentPregnancy?.id == id) {
        _currentPregnancy = pregnancy;
      }
      
      return pregnancy;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Delete pregnancy
  Future<void> deletePregnancy(String id) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await _service.deletePregnancy(id);
      _pregnancies.removeWhere((p) => p.id == id);
      if (_currentPregnancy?.id == id) {
        _currentPregnancy = _pregnancies.isNotEmpty ? _pregnancies.first : null;
      }
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Get milestone for current pregnancy
  Future<PregnancyMilestone> getMilestone(String pregnancyId) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _currentMilestone = await _service.getMilestone(pregnancyId);
      return _currentMilestone!;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Get milestone by week
  Future<PregnancyMilestone> getMilestoneByWeek(int week) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final milestone = await _service.getMilestoneByWeek(week);
      return milestone;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Set current pregnancy
  void setCurrentPregnancy(Pregnancy pregnancy) {
    _currentPregnancy = pregnancy;
    notifyListeners();
  }

  /// Clear error
  void clearError() {
    _error = null;
    notifyListeners();
  }
}
