/// Checkup Plan Screen
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../../models/checkup_plan.dart';
import '../../services/reminder_service.dart';

class CheckupPlanScreen extends StatefulWidget {
  final String pregnancyId;

  const CheckupPlanScreen({Key? key, required this.pregnancyId}) : super(key: key);

  @override
  State<CheckupPlanScreen> createState() => _CheckupPlanScreenState();
}

class _CheckupPlanScreenState extends State<CheckupPlanScreen> {
  final ReminderService _reminderService = ReminderService();
  List<CheckupPlan> _plans = [];
  bool _isLoading = true;
  String? _error;
  String? _selectedFilter;

  @override
  void initState() {
    super.initState();
    _loadPlans();
  }

  Future<void> _loadPlans() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final response = await _reminderService.getCheckupPlans(
        pregnancyId: widget.pregnancyId,
        status: _selectedFilter,
      );
      setState(() {
        _plans = response.plans;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = 'Failed to load checkup plans: $e';
        _isLoading = false;
      });
    }
  }

  Future<void> _markAsCompleted(CheckupPlan plan) async {
    try {
      await _reminderService.updateCheckupPlan(
        plan.id,
        status: 'completed',
        actualDate: DateTime.now(),
      );
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Checkup marked as completed!')),
      );
      _loadPlans();
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Failed to update: $e')),
      );
    }
  }

  Future<void> _scheduleAppointment(CheckupPlan plan) async {
    final pickedDate = await showDatePicker(
      context: context,
      initialDate: plan.recommendedDate ?? DateTime.now(),
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 90)),
    );

    if (pickedDate != null) {
      final pickedTime = await showTimePicker(
        context: context,
        initialTime: TimeOfDay.now(),
      );

      if (pickedTime != null) {
        final appointmentTime = DateTime(
          pickedDate.year,
          pickedDate.month,
          pickedDate.day,
          pickedTime.hour,
          pickedTime.minute,
        );

        try {
          await _reminderService.updateCheckupPlan(
            plan.id,
            status: 'scheduled',
            appointmentTime: appointmentTime,
          );
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Appointment scheduled!')),
          );
          _loadPlans();
        } catch (e) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Failed to schedule: $e')),
          );
        }
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Prenatal Checkup Plan'),
        actions: [
          IconButton(
            icon: const Icon(Icons.filter_list),
            onPressed: _showFilterDialog,
          ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadPlans,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(Icons.error_outline, size: 48, color: Colors.red[300]),
                      const SizedBox(height: 16),
                      Text(_error!, style: TextStyle(color: Colors.red[700])),
                      const SizedBox(height: 16),
                      ElevatedButton(
                        onPressed: _loadPlans,
                        child: const Text('Retry'),
                      ),
                    ],
                  ),
                )
              : _plans.isEmpty
                  ? Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(Icons.calendar_today, size: 64, color: Colors.grey[400]),
                          const SizedBox(height: 16),
                          Text(
                            'No checkup plans yet',
                            style: TextStyle(
                              fontSize: 18,
                              color: Colors.grey[600],
                            ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            'Generate a plan based on your due date',
                            style: TextStyle(color: Colors.grey[500]),
                          ),
                        ],
                      ),
                    )
                  : RefreshIndicator(
                      onRefresh: _loadPlans,
                      child: ListView.builder(
                        padding: const EdgeInsets.all(8),
                        itemCount: _plans.length,
                        itemBuilder: (context, index) {
                          final plan = _plans[index];
                          return _buildPlanCard(plan);
                        },
                      ),
                    ),
    );
  }

  Widget _buildPlanCard(CheckupPlan plan) {
    final isCompleted = plan.status == CheckupPlanStatus.completed;
    final isSkipped = plan.status == CheckupPlanStatus.skipped;
    final isOverdue = plan.isOverdue;

    return Card(
      margin: const EdgeInsets.symmetric(vertical: 4, horizontal: 8),
      color: isCompleted
          ? Colors.green[50]
          : isSkipped
              ? Colors.grey[200]
              : isOverdue
                  ? Colors.red[50]
                  : null,
      child: ExpansionTile(
        leading: CircleAvatar(
          backgroundColor: isCompleted
              ? Colors.green
              : isSkipped
                  ? Colors.grey
                  : isOverdue
                      ? Colors.red
                      : Colors.blue,
          child: Text(
            '${plan.gestationalWeek}',
            style: const TextStyle(color: Colors.white, fontSize: 14),
          ),
        ),
        title: Text(
          plan.checkupType,
          style: TextStyle(
            decoration: isCompleted || isSkipped ? TextDecoration.lineThrough : null,
            fontWeight: FontWeight.bold,
          ),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const SizedBox(height: 4),
            if (plan.recommendedDate != null)
              Text(
                'Recommended: ${plan.formattedDate}',
                style: TextStyle(
                  color: isOverdue ? Colors.red : Colors.grey[600],
                  fontSize: 12,
                ),
              ),
            if (plan.appointmentTime != null)
              Text(
                'Appointment: ${DateFormat('yyyy-MM-dd HH:mm').format(plan.appointmentTime!)}',
                style: const TextStyle(color: Colors.blue, fontSize: 12),
              ),
            if (plan.hospital != null)
              Text(
                'Hospital: ${plan.hospital}',
                style: const TextStyle(fontSize: 12),
              ),
          ],
        ),
        trailing: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (isOverdue || plan.status == CheckupPlanStatus.planned)
              IconButton(
                icon: const Icon(Icons.calendar_today),
                color: Colors.blue,
                onPressed: () => _scheduleAppointment(plan),
                tooltip: 'Schedule',
              ),
            if (!isCompleted && !isSkipped)
              IconButton(
                icon: const Icon(Icons.check_circle),
                color: Colors.green,
                onPressed: () => _markAsCompleted(plan),
                tooltip: 'Complete',
              ),
            const Icon(Icons.expand_more),
          ],
        ),
        children: [
          if (plan.description != null)
            Padding(
              padding: const EdgeInsets.all(16),
              child: Text(plan.description!),
            ),
          if (plan.notes != null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Row(
                children: [
                  const Icon(Icons.note, size: 16, color: Colors.grey),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      plan.notes!,
                      style: const TextStyle(color: Colors.grey),
                    ),
                  ),
                ],
              ),
            ),
          Padding(
            padding: const EdgeInsets.all(8),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                if (plan.isMandatory)
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: Colors.orange[100],
                      borderRadius: BorderRadius.circular(4),
                    ),
                    child: Text(
                      'Mandatory',
                      style: TextStyle(color: Colors.orange[900], fontSize: 12),
                    ),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  void _showFilterDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Filter Plans'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ListTile(
              title: const Text('All'),
              leading: Radio<String>(
                value: null,
                groupValue: _selectedFilter,
                onChanged: (value) {
                  setState(() => _selectedFilter = value);
                  Navigator.pop(context);
                  _loadPlans();
                },
              ),
            ),
            ListTile(
              title: const Text('Planned'),
              leading: Radio<String>(
                value: 'planned',
                groupValue: _selectedFilter,
                onChanged: (value) {
                  setState(() => _selectedFilter = value);
                  Navigator.pop(context);
                  _loadPlans();
                },
              ),
            ),
            ListTile(
              title: const Text('Scheduled'),
              leading: Radio<String>(
                value: 'scheduled',
                groupValue: _selectedFilter,
                onChanged: (value) {
                  setState(() => _selectedFilter = value);
                  Navigator.pop(context);
                  _loadPlans();
                },
              ),
            ),
            ListTile(
              title: const Text('Completed'),
              leading: Radio<String>(
                value: 'completed',
                groupValue: _selectedFilter,
                onChanged: (value) {
                  setState(() => _selectedFilter = value);
                  Navigator.pop(context);
                  _loadPlans();
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
