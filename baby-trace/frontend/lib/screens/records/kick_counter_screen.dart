import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import 'package:fl_chart/fl_chart.dart';
import 'dart:async';
import '../../services/records_service.dart';
import '../../models/records.dart';
import '../../providers/pregnancy_provider.dart';

class KickCounterScreen extends StatefulWidget {
  const KickCounterScreen({super.key});

  @override
  State<KickCounterScreen> createState() => _KickCounterScreenState();
}

class _KickCounterScreenState extends State<KickCounterScreen> {
  int _kickCount = 0;
  int _sessionDuration = 0; // in seconds
  bool _isCounting = false;
  Timer? _timer;
  DateTime? _startTime;
  
  bool _isLoading = false;
  List<BabyKickCount> _kickRecords = [];
  BabyKickStats? _stats;
  
  final List<int> _presetDurations = [30, 60, 120]; // minutes
  int _selectedDuration = 60; // default 60 minutes

  @override
  void initState() {
    super.initState();
    _loadKickRecords();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _loadKickRecords() async {
    setState(() => _isLoading = true);
    
    try {
      final pregnancyProvider = context.read<PregnancyProvider>();
      final pregnancyId = pregnancyProvider.currentPregnancy?.id;
      
      if (pregnancyId != null) {
        final recordsService = context.read<RecordsService>();
        final records = await recordsService.getBabyKickCounts(pregnancyId);
        final stats = await recordsService.getBabyKickStats(pregnancyId);
        
        setState(() {
          _kickRecords = records;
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

  void _startCounting() {
    setState(() {
      _isCounting = true;
      _kickCount = 0;
      _sessionDuration = 0;
      _startTime = DateTime.now();
    });
    
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      setState(() {
        _sessionDuration++;
        
        // Auto-stop when reaching selected duration
        if (_sessionDuration >= _selectedDuration * 60) {
          _stopCounting();
        }
      });
    });
  }

  void _stopCounting() async {
    _timer?.cancel();
    
    if (_kickCount > 0 && _startTime != null) {
      setState(() => _isLoading = true);
      
      try {
        final pregnancyProvider = context.read<PregnancyProvider>();
        final pregnancyId = pregnancyProvider.currentPregnancy?.id;
        
        if (pregnancyId != null) {
          final recordsService = context.read<RecordsService>();
          await recordsService.createBabyKickCount(
            pregnancyId: pregnancyId,
            kickCount: _kickCount,
            durationMinutes: (_sessionDuration / 60).round(),
            startTime: _startTime!,
            endTime: DateTime.now(),
          );
          
          if (mounted) {
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(content: Text('胎动记录已保存')),
            );
            _loadKickRecords();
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
    
    setState(() {
      _isCounting = false;
      _kickCount = 0;
      _sessionDuration = 0;
      _startTime = null;
    });
  }

  void _recordKick() {
    if (_isCounting) {
      setState(() => _kickCount++);
      
      // Haptic feedback
      HapticFeedback.lightImpact();
    }
  }

  String _formatDuration(int seconds) {
    final minutes = seconds ~/ 60;
    final secs = seconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('胎动计数'),
        actions: [
          IconButton(
            icon: const Icon(Icons.history),
            onPressed: () => _showHistoryDialog(),
          ),
        ],
      ),
      body: _isLoading && !_isCounting
          ? const Center(child: CircularProgressIndicator())
          : _isCounting
              ? _buildCountingView()
              : _buildIdleView(),
    );
  }

  Widget _buildIdleView() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Stats summary
          if (_stats != null) _buildStatsCard(),
          
          const SizedBox(height: 24),
          
          // Instructions
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '如何数胎动',
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 12),
                  const Text('1. 选择计数时长（推荐 60 分钟）'),
                  const SizedBox(height: 8),
                  const Text('2. 点击"开始计数"按钮'),
                  const SizedBox(height: 8),
                  const Text('3. 每次感觉到胎动点击屏幕下方的按钮'),
                  const SizedBox(height: 8),
                  const Text('4. 计数结束后自动保存记录'),
                  const SizedBox(height: 12),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.orange[50],
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Row(
                      children: [
                        Icon(Icons.info, color: Colors.orange[700]),
                        const SizedBox(width: 8),
                        Expanded(
                          child: Text(
                            '孕 28 周后建议每天数胎动，正常情况每小时 3-5 次，12 小时不少于 10 次',
                            style: TextStyle(color: Colors.orange[900], fontSize: 13),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
          
          const SizedBox(height: 24),
          
          // Duration selection
          Text(
            '选择计数时长',
            style: Theme.of(context).textTheme.titleMedium,
          ),
          const SizedBox(height: 12),
          Row(
            children: _presetDurations.map((duration) {
              final isSelected = _selectedDuration == duration;
              return Expanded(
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 4),
                  child: ElevatedButton(
                    onPressed: () => setState(() => _selectedDuration = duration),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: isSelected
                          ? Theme.of(context).colorScheme.primary
                          : Colors.grey[200],
                      foregroundColor: isSelected
                          ? Theme.of(context).colorScheme.onPrimary
                          : Colors.grey[800],
                      padding: const EdgeInsets.symmetric(vertical: 16),
                    ),
                    child: Text('$duration 分钟'),
                  ),
                ),
              );
            }).toList(),
          ),
          
          const SizedBox(height: 32),
          
          // Start button
          ElevatedButton(
            onPressed: _startCounting,
            style: ElevatedButton.styleFrom(
              padding: const EdgeInsets.symmetric(vertical: 20),
              backgroundColor: Theme.of(context).colorScheme.primary,
            ),
            child: const Text(
              '开始计数',
              style: TextStyle(fontSize: 18),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCountingView() {
    final hoursPerKick = _sessionDuration > 0 && _kickCount > 0
        ? (_kickCount / (_sessionDuration / 3600)).toStringAsFixed(1)
        : '0';

    return Column(
      children: [
        Expanded(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                // Timer
                Text(
                  _formatDuration(_sessionDuration),
                  style: Theme.of(context).textTheme.displayLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                    fontFeatures: const [FontFeature.tabularFigures()],
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  '目标：$_selectedDuration 分钟',
                  style: TextStyle(color: Colors.grey[600]),
                ),
                
                const SizedBox(height: 48),
                
                // Kick count
                Container(
                  width: 200,
                  height: 200,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: Theme.of(context).colorScheme.primaryContainer,
                  ),
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(
                        _kickCount.toString(),
                        style: Theme.of(context).textTheme.displayMedium?.copyWith(
                          fontWeight: FontWeight.bold,
                          color: Theme.of(context).colorScheme.onPrimaryContainer,
                        ),
                      ),
                      Text(
                        '次胎动',
                        style: TextStyle(
                          color: Theme.of(context).colorScheme.onPrimaryContainer,
                        ),
                      ),
                    ],
                  ),
                ),
                
                const SizedBox(height: 32),
                
                // Rate
                Text(
                  '频率：$hoursPerKick 次/小时',
                  style: const TextStyle(fontSize: 16),
                ),
              ],
            ),
          ),
        ),
        
        // Big button
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              SizedBox(
                width: 200,
                height: 200,
                child: FloatingActionButton(
                  onPressed: _recordKick,
                  backgroundColor: Theme.of(context).colorScheme.primary,
                  child: const Icon(Icons.touch_app, size: 64),
                ),
              ),
              const SizedBox(height: 16),
              const Text('感觉胎动就点一下'),
              const SizedBox(height: 24),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton(
                      onPressed: () {
                        _timer?.cancel();
                        setState(() {
                          _isCounting = false;
                          _kickCount = 0;
                          _sessionDuration = 0;
                        });
                      },
                      style: OutlinedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                      ),
                      child: const Text('取消'),
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: ElevatedButton(
                      onPressed: _stopCounting,
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                      ),
                      child: const Text('结束'),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildStatsCard() {
    if (_stats == null) return const SizedBox.shrink();
    
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '胎动统计',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 12),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children: [
                _buildStatItem('总次数', '${_stats!.totalKicks}'),
                _buildStatItem('平均', '${_stats!.averageKicksPerHour}次/时'),
                _buildStatItem('24 小时', '${_stats!.last24hKicks}'),
              ],
            ),
            if (_stats!.warning != null) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.red[50],
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(Icons.warning, color: Colors.red[700]),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        _stats!.warning!,
                        style: TextStyle(color: Colors.red[900]),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ],
        ),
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

  void _showHistoryDialog() {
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
                '胎动记录历史',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
            Expanded(
              child: ListView.builder(
                controller: scrollController,
                itemCount: _kickRecords.length,
                itemBuilder: (context, index) {
                  final record = _kickRecords[index];
                  return ListTile(
                    leading: const CircleAvatar(
                      child: Icon(Icons.favorite),
                    ),
                    title: Text('${record.kickCount} 次'),
                    subtitle: Text(
                      '${record.durationMinutes}分钟 · ${DateFormat('MM-dd HH:mm').format(record.startTime)}',
                    ),
                    trailing: Text(
                      '${record.kicksPerHour.toStringAsFixed(1)}次/时',
                      style: const TextStyle(fontWeight: FontWeight.bold),
                    ),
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
