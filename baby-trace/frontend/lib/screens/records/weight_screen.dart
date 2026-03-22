import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import 'package:fl_chart/fl_chart.dart';
import '../../services/records_service.dart';
import '../../models/records.dart';
import '../../providers/pregnancy_provider.dart';

class WeightScreen extends StatefulWidget {
  const WeightScreen({super.key});

  @override
  State<WeightScreen> createState() => _WeightScreenState();
}

class _WeightScreenState extends State<WeightScreen> {
  final _formKey = GlobalKey<FormState>();
  final _weightController = TextEditingController();
  final _notesController = TextEditingController();
  
  String _unit = 'kg';
  DateTime _selectedDate = DateTime.now();
  bool _isLoading = false;
  bool _showChart = false;
  
  List<WeightLog> _weightLogs = [];
  WeightStats? _stats;

  @override
  void initState() {
    super.initState();
    _loadWeightLogs();
  }

  @override
  void dispose() {
    _weightController.dispose();
    _notesController.dispose();
    super.dispose();
  }

  Future<void> _loadWeightLogs() async {
    setState(() => _isLoading = true);
    
    try {
      final pregnancyProvider = context.read<PregnancyProvider>();
      final pregnancyId = pregnancyProvider.currentPregnancy?.id;
      
      if (pregnancyId != null) {
        final recordsService = context.read<RecordsService>();
        final logs = await recordsService.getWeightLogs(pregnancyId);
        final stats = await recordsService.getWeightStats(pregnancyId);
        
        setState(() {
          _weightLogs = logs;
          _stats = stats;
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('加载失败：$e')),
        );
      }
    } finally {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _saveWeightLog() async {
    if (!_formKey.currentState!.validate()) return;
    
    setState(() => _isLoading = true);
    
    try {
      final pregnancyProvider = context.read<PregnancyProvider>();
      final pregnancyId = pregnancyProvider.currentPregnancy?.id;
      
      if (pregnancyId != null) {
        final weight = double.parse(_weightController.text);
        final recordsService = context.read<RecordsService>();
        
        await recordsService.createWeightLog(
          pregnancyId: pregnancyId,
          weight: weight,
          unit: _unit,
          recordedAt: _selectedDate,
          notes: _notesController.text.isEmpty ? null : _notesController.text,
        );
        
        if (mounted) {
          Navigator.pop(context);
          _loadWeightLogs();
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('体重记录已保存')),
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

  void _showAddWeightDialog() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (context) => Padding(
        padding: EdgeInsets.only(
          bottom: MediaQuery.of(context).viewInsets.bottom,
          left: 24,
          right: 24,
          top: 24,
        ),
        child: Form(
          key: _formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                '记录体重',
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 24),
              
              // Weight input
              Row(
                children: [
                  Expanded(
                    flex: 3,
                    child: TextFormField(
                      controller: _weightController,
                      keyboardType: const TextInputType.numberWithOptions(decimal: true),
                      decoration: const InputDecoration(
                        labelText: '体重',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.monitor_weight),
                      ),
                      validator: (value) {
                        if (value == null || value.isEmpty) {
                          return '请输入体重';
                        }
                        final weight = double.tryParse(value);
                        if (weight == null || weight <= 0) {
                          return '请输入有效的体重值';
                        }
                        return null;
                      },
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: DropdownButtonFormField<String>(
                      value: _unit,
                      decoration: const InputDecoration(
                        labelText: '单位',
                        border: OutlineInputBorder(),
                      ),
                      items: const [
                        DropdownMenuItem(value: 'kg', child: Text('kg')),
                        DropdownMenuItem(value: 'jin', child: Text('斤')),
                      ],
                      onChanged: (value) {
                        setState(() => _unit = value!);
                      },
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              
              // Date picker
              ListTile(
                leading: const Icon(Icons.calendar_today),
                title: Text('日期：${DateFormat('yyyy-MM-dd').format(_selectedDate)}'),
                onTap: () async {
                  final date = await showDatePicker(
                    context: context,
                    initialDate: _selectedDate,
                    firstDate: DateTime.now().subtract(const Duration(days: 365)),
                    lastDate: DateTime.now(),
                  );
                  if (date != null) {
                    setState(() => _selectedDate = date);
                  }
                },
              ),
              const SizedBox(height: 16),
              
              // Notes
              TextFormField(
                controller: _notesController,
                maxLines: 2,
                decoration: const InputDecoration(
                  labelText: '备注 (可选)',
                  border: OutlineInputBorder(),
                  hintText: '如：晨起空腹、饭后等',
                ),
              ),
              const SizedBox(height: 24),
              
              // Save button
              ElevatedButton(
                onPressed: _isLoading ? null : _saveWeightLog,
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: _isLoading
                    ? const SizedBox(
                        height: 20,
                        width: 20,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Text('保存记录'),
              ),
              const SizedBox(height: 16),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('体重记录'),
        actions: [
          IconButton(
            icon: Icon(_showChart ? Icons.list : Icons.bar_chart),
            onPressed: () => setState(() => _showChart = !_showChart),
            tooltip: _showChart ? '列表视图' : '图表视图',
          ),
        ],
      ),
      body: _isLoading && _weightLogs.isEmpty
          ? const Center(child: CircularProgressIndicator())
          : _showChart
              ? _buildChartView()
              : _buildListView(),
      floatingActionButton: FloatingActionButton(
        onPressed: _showAddWeightDialog,
        child: const Icon(Icons.add),
      ),
    );
  }

  Widget _buildListView() {
    if (_weightLogs.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.monitor_weight_outlined, size: 64, color: Colors.grey[400]),
            const SizedBox(height: 16),
            Text(
              '暂无体重记录',
              style: TextStyle(color: Colors.grey[600], fontSize: 16),
            ),
            const SizedBox(height: 8),
            Text(
              '点击右下角按钮添加第一条记录',
              style: TextStyle(color: Colors.grey[500]),
            ),
          ],
        ),
      );
    }

    return Column(
      children: [
        // Stats summary
        if (_stats != null) _buildStatsCard(),
        
        Expanded(
          child: ListView.builder(
            padding: const EdgeInsets.all(16),
            itemCount: _weightLogs.length,
            itemBuilder: (context, index) {
              final log = _weightLogs[index];
              final displayWeight = log.unit == 'kg' 
                  ? '${log.weight.toStringAsFixed(1)} kg'
                  : '${log.weight.toStringAsFixed(1)} 斤';
              
              return Card(
                margin: const EdgeInsets.only(bottom: 8),
                child: ListTile(
                  leading: CircleAvatar(
                    child: const Icon(Icons.monitor_weight),
                  ),
                  title: Text(displayWeight, style: const TextStyle(fontSize: 18)),
                  subtitle: Text(DateFormat('yyyy 年 MM 月 dd 日').format(log.recordedAt)),
                  trailing: log.notes != null && log.notes!.isNotEmpty
                      ? const Icon(Icons.note, color: Colors.grey)
                      : null,
                  isThreeLine: log.notes != null && log.notes!.isNotEmpty,
                ),
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _buildStatsCard() {
    if (_stats == null) return const SizedBox.shrink();
    
    return Container(
      margin: const EdgeInsets.all(16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.primaryContainer,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            '体重统计',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              _buildStatItem('初始体重', '${_stats!.firstWeight ?? 0} kg'),
              _buildStatItem('当前体重', '${_stats!.lastWeight ?? 0} kg'),
              _buildStatItem('累计增重', '${_stats!.totalGain ?? 0} kg'),
            ],
          ),
          const SizedBox(height: 8),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              _buildStatItem('本周增重', '${_stats!.weeklyGain ?? 0} kg'),
              _buildStatItem('平均周增重', '${_stats!.averageWeeklyGain ?? 0} kg'),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatItem(String label, String value) {
    return Column(
      children: [
        Text(value, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        const SizedBox(height: 4),
        Text(label, style: TextStyle(color: Colors.grey[600], fontSize: 12)),
      ],
    );
  }

  Widget _buildChartView() {
    if (_weightLogs.length < 2) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.insights_outlined, size: 64, color: Colors.grey[400]),
            const SizedBox(height: 16),
            Text(
              '数据不足',
              style: TextStyle(color: Colors.grey[600], fontSize: 16),
            ),
            const SizedBox(height: 8),
            Text(
              '至少需要 2 条记录才能显示图表',
              style: TextStyle(color: Colors.grey[500]),
            ),
          ],
        ),
      );
    }

    // Prepare data for chart
    final sortedLogs = List<WeightLog>.from(_weightLogs)..sort((a, b) => a.recordedAt.compareTo(b.recordedAt));
    
    final spots = sortedLogs.asMap().entries.map((entry) {
      final index = entry.key;
      final log = entry.value;
      final weight = log.unit == 'kg' ? log.weight : log.weight / 2;
      return FlSpot(index.toDouble(), weight);
    }).toList();

    return Column(
      children: [
        if (_stats != null) _buildStatsCard(),
        Expanded(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: LineChart(
              LineChartData(
                gridData: FlGridData(show: true),
                titlesData: FlTitlesData(
                  leftTitles: AxisTitles(
                    sideTitles: SideTitles(showTitles: true),
                  ),
                  bottomTitles: AxisTitles(
                    sideTitles: SideTitles(
                      showTitles: true,
                      getTitlesWidget: (value, meta) {
                        final index = value.toInt();
                        if (index >= 0 && index < sortedLogs.length) {
                          final date = sortedLogs[index].recordedAt;
                          return Text(
                            '${date.month}/${date.day}',
                            style: const TextStyle(fontSize: 10),
                          );
                        }
                        return const Text('');
                      },
                      reservedSize: 30,
                    ),
                  ),
                  topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                  rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
                ),
                borderData: FlBorderData(show: true),
                lineBarsData: [
                  LineChartBarData(
                    spots: spots,
                    isCurved: true,
                    color: Theme.of(context).colorScheme.primary,
                    barWidth: 3,
                    dotData: const FlDotData(show: true),
                    belowBarData: BarAreaData(
                      show: true,
                      color: Theme.of(context).colorScheme.primary.withOpacity(0.1),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }
}
