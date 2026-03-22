import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../../services/records_service.dart';
import '../../models/records.dart';
import '../../providers/pregnancy_provider.dart';

class CreateCheckupScreen extends StatefulWidget {
  const CreateCheckupScreen({super.key});

  @override
  State<CreateCheckupScreen> createState() => _CreateCheckupScreenState();
}

class _CreateCheckupScreenState extends State<CreateCheckupScreen> {
  final _formKey = GlobalKey<FormState>();
  
  final _checkupTypeController = TextEditingController();
  final _hospitalController = TextEditingController();
  final _doctorController = TextEditingController();
  final _gestationalWeekController = TextEditingController();
  final _babyHeartbeatController = TextEditingController();
  final _babyWeightController = TextEditingController();
  final _fundalHeightController = TextEditingController();
  final _bloodPressureController = TextEditingController();
  final _ultrasoundController = TextEditingController();
  final _recommendationsController = TextEditingController();
  
  DateTime _recordedDate = DateTime.now();
  DateTime? _nextCheckupDate;
  bool _isLoading = false;
  
  List<CheckupTemplate> _templates = [];
  String? _selectedCategory;

  @override
  void initState() {
    super.initState();
    _loadTemplates();
  }

  @override
  void dispose() {
    _checkupTypeController.dispose();
    _hospitalController.dispose();
    _doctorController.dispose();
    _gestationalWeekController.dispose();
    _babyHeartbeatController.dispose();
    _babyWeightController.dispose();
    _fundalHeightController.dispose();
    _bloodPressureController.dispose();
    _ultrasoundController.dispose();
    _recommendationsController.dispose();
    super.dispose();
  }

  Future<void> _loadTemplates() async {
    try {
      final recordsService = context.read<RecordsService>();
      final templates = await recordsService.getCheckupTemplates();
      setState(() => _templates = templates);
    } catch (e) {
      // Silently fail, templates are optional
    }
  }

  Future<void> _saveCheckup() async {
    if (!_formKey.currentState!.validate()) return;
    
    setState(() => _isLoading = true);
    
    try {
      final pregnancyProvider = context.read<PregnancyProvider>();
      final pregnancyId = pregnancyProvider.currentPregnancy?.id;
      
      if (pregnancyId != null) {
        final recordsService = context.read<RecordsService>();
        
        await recordsService.createCheckupRecord(
          pregnancyId: pregnancyId,
          checkupType: _checkupTypeController.text,
          hospital: _hospitalController.text.isEmpty ? null : _hospitalController.text,
          doctor: _doctorController.text.isEmpty ? null : _doctorController.text,
          gestationalWeek: _gestationalWeekController.text.isEmpty 
              ? null 
              : int.parse(_gestationalWeekController.text),
          babyHeartbeat: _babyHeartbeatController.text.isEmpty 
              ? null 
              : int.parse(_babyHeartbeatController.text),
          babyWeightEstimate: _babyWeightController.text.isEmpty 
              ? null 
              : int.parse(_babyWeightController.text),
          fundalHeight: _fundalHeightController.text.isEmpty 
              ? null 
              : double.parse(_fundalHeightController.text),
          bloodPressure: _bloodPressureController.text.isEmpty 
              ? null 
              : _bloodPressureController.text,
          ultrasoundFindings: _ultrasoundController.text.isEmpty 
              ? null 
              : _ultrasoundController.text,
          recommendations: _recommendationsController.text.isEmpty 
              ? null 
              : _recommendationsController.text,
          recordedAt: _recordedDate,
          nextCheckupDate: _nextCheckupDate,
        );
        
        if (mounted) {
          Navigator.pop(context);
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('产检记录已保存')),
          );
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('保存失败：$e')),
        );
      }
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('添加产检记录'),
        actions: [
          TextButton(
            onPressed: _isLoading ? null : _saveCheckup,
            child: _isLoading
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Text('保存'),
          ),
        ],
      ),
      body: Form(
        key: _formKey,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            // Basic info section
            _buildSectionTitle('基本信息'),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    // Checkup type with template selector
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _checkupTypeController,
                            decoration: const InputDecoration(
                              labelText: '产检类型 *',
                              border: OutlineInputBorder(),
                              hintText: '如：常规检查、NT 检查、大排畸',
                            ),
                            validator: (value) {
                              if (value == null || value.isEmpty) {
                                return '请输入产检类型';
                              }
                              return null;
                            },
                          ),
                        ),
                        const SizedBox(width: 8),
                        IconButton(
                          icon: const Icon(Icons.list),
                          onPressed: _showTemplateSelector,
                          tooltip: '从模板选择',
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    
                    // Date
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: const Icon(Icons.calendar_today),
                      title: Text('检查日期：${DateFormat('yyyy-MM-dd').format(_recordedDate)}'),
                      onTap: () async {
                        final date = await showDatePicker(
                          context: context,
                          initialDate: _recordedDate,
                          firstDate: DateTime(2020),
                          lastDate: DateTime.now(),
                        );
                        if (date != null) {
                          setState(() => _recordedDate = date);
                        }
                      },
                    ),
                    const SizedBox(height: 8),
                    
                    // Hospital
                    TextFormField(
                      controller: _hospitalController,
                      decoration: const InputDecoration(
                        labelText: '医院',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.location_on),
                      ),
                    ),
                    const SizedBox(height: 16),
                    
                    // Doctor
                    TextFormField(
                      controller: _doctorController,
                      decoration: const InputDecoration(
                        labelText: '医生',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.person),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            
            const SizedBox(height: 24),
            
            // Measurements section
            _buildSectionTitle('检查数据'),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _gestationalWeekController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(
                              labelText: '孕周',
                              border: OutlineInputBorder(),
                              suffixText: '周',
                            ),
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _babyHeartbeatController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(
                              labelText: '胎心率',
                              border: OutlineInputBorder(),
                              suffixText: 'bpm',
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _babyWeightController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(
                              labelText: '预估体重',
                              border: OutlineInputBorder(),
                              suffixText: 'g',
                            ),
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _fundalHeightController,
                            keyboardType: TextInputType.number,
                            decoration: const InputDecoration(
                              labelText: '宫高',
                              border: OutlineInputBorder(),
                              suffixText: 'cm',
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    
                    // Blood pressure
                    TextFormField(
                      controller: _bloodPressureController,
                      decoration: const InputDecoration(
                        labelText: '血压',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.favorite),
                        hintText: '如：120/80',
                      ),
                    ),
                  ],
                ),
              ),
            ),
            
            const SizedBox(height: 24),
            
            // Notes section
            _buildSectionTitle('检查结果'),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  children: [
                    // Ultrasound findings
                    TextFormField(
                      controller: _ultrasoundController,
                      maxLines: 3,
                      decoration: const InputDecoration(
                        labelText: 'B 超结果',
                        border: OutlineInputBorder(),
                        hintText: '描述 B 超检查的主要发现',
                      ),
                    ),
                    const SizedBox(height: 16),
                    
                    // Recommendations
                    TextFormField(
                      controller: _recommendationsController,
                      maxLines: 3,
                      decoration: const InputDecoration(
                        labelText: '医生建议',
                        border: OutlineInputBorder(),
                        hintText: '记录医生的建议和注意事项',
                      ),
                    ),
                    const SizedBox(height: 16),
                    
                    // Next checkup date
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: const Icon(Icons.event),
                      title: Text(
                        _nextCheckupDate != null
                            ? '下次产检：${DateFormat('yyyy-MM-dd').format(_nextCheckupDate!)}'
                            : '下次产检日期',
                      ),
                      trailing: _nextCheckupDate != null
                          ? IconButton(
                              icon: const Icon(Icons.clear),
                              onPressed: () => setState(() => _nextCheckupDate = null),
                            )
                          : null,
                      onTap: () async {
                        final date = await showDatePicker(
                          context: context,
                          initialDate: DateTime.now().add(const Duration(days: 14)),
                          firstDate: DateTime.now(),
                          lastDate: DateTime.now().add(const Duration(days: 365)),
                        );
                        if (date != null) {
                          setState(() => _nextCheckupDate = date);
                        }
                      },
                    ),
                  ],
                ),
              ),
            ),
            
            const SizedBox(height: 32),
            
            // Save button
            ElevatedButton(
              onPressed: _isLoading ? null : _saveCheckup,
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
              ),
              child: _isLoading
                  ? const SizedBox(
                      height: 20,
                      width: 20,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Text(
                      '保存产检记录',
                      style: TextStyle(fontSize: 16),
                    ),
            ),
            const SizedBox(height: 16),
          ],
        ),
      ),
    );
  }

  Widget _buildSectionTitle(String title) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Text(
        title,
        style: Theme.of(context).textTheme.titleMedium?.copyWith(
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }

  void _showTemplateSelector() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.6,
        maxChildSize: 0.9,
        minChildSize: 0.4,
        expand: false,
        builder: (context, scrollController) => Column(
          children: [
            Padding(
              padding: const EdgeInsets.all(16),
              child: Text(
                '选择产检类型模板',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
            Expanded(
              child: ListView.builder(
                controller: scrollController,
                itemCount: _templates.length,
                itemBuilder: (context, index) {
                  final template = _templates[index];
                  return ListTile(
                    title: Text(template.name),
                    subtitle: Text(template.description ?? ''),
                    trailing: template.unit != null
                        ? Text(template.unit!, style: TextStyle(color: Colors.grey[600]))
                        : null,
                    onTap: () {
                      _checkupTypeController.text = template.name;
                      Navigator.pop(context);
                    },
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
