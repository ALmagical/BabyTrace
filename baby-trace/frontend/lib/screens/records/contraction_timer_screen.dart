import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import 'package:fl_chart/fl_chart.dart';
import 'dart:async';
import '../../services/records_service.dart';
import '../../models/records.dart';
import '../../providers/pregnancy_provider.dart';

class ContractionTimerScreen extends StatefulWidget {
  const ContractionTimerScreen({super.key});

  @override
  State<ContractionTimerScreen> createState() => _ContractionTimerScreenState();
}

class _ContractionTimerScreenState extends State<ContractionTimerScreen> {
  bool _isTiming = false;
  DateTime? _contractionStart;
  DateTime? _contractionEnd;
  int _currentDuration = 0; // seconds
  Timer? _timer;
  
  List<ContractionRecord> _contractions = [];
  ContractionStats? _stats;
  bool _isLoading = false;
  
  int _selectedIntensity = 5;

  @override
  void initState() {
    super.initState();
    _loadContractions();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _loadContractions() async {
    setState(() => _isLoading = true);
    
    try {
      final pregnancyProvider = context.read<PregnancyProvider>();
      final pregnancyId = pregnancyProvider.currentPregnancy?.id;
      
      if (pregnancyId != null) {
        final recordsService = context.read<RecordsService>();
        final contractions = await recordsService.getContractionRecords(pregnancyId);
        final stats = await recordsService.getContractionStats(pregnancyId);
        
        setState(() {
          _contractions = contractions;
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

  void _startContraction() {
    setState(() {
      _isTiming = true;
      _contractionStart = DateTime.now();
      _contractionEnd = null;
      _currentDuration = 0;
    });
    
    _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
      setState(() {
        _currentDuration++;
      });
    });
    
    HapticFeedback.mediumImpact();
  }

  void _endContraction() async {
    _timer?.cancel();
    
    if (_contractionStart != null) {
      _contractionEnd = DateTime.now();
      
      setState(() => _isLoading = true);
      
      try {
        final pregnancyProvider = context.read<PregnancyProvider>();
        final pregnancyId = pregnancyProvider.currentPregnancy?.id;
        
        if (pregnancyId != null) {
          final recordsService = context.read<RecordsService>();
          await recordsService.createContraction(
            pregnancyId: pregnancyId,
            startTime: _contractionStart!,
            endTime: _contractionEnd!,
            durationSeconds: _currentDuration,
            intensity: _selectedIntensity,
          );
          
          if (mounted) {
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(content: Text('宫缩记录已保存')),
            );
            _loadContractions();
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
      _isTiming = false;
      _contractionStart = null;
      _contractionEnd = null;
      _currentDuration = 0;
    });
  }

  String _formatDuration(int seconds) {
    final minutes = seconds ~/ 60;
    final secs = seconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
  }

  String _formatDateTime(DateTime dt) {
    return DateFormat('HH:mm').format(dt);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('宫缩计时'),
        actions: [
          if (_contractions.isNotEmpty)
            IconButton(
              icon: const Icon(Icons.delete_sweep),
              onPressed: _clearAllRecords,
              tooltip: '清空记录',
            ),
        ],
      ),
      body: _isLoading && !_isTiming
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                // Stats summary
                if (_stats != null && _stats!.totalContractions > 0)
                  _buildStatsCard(),
                
                // Timer display
                Expanded(
                  child: _isTiming
                      ? _buildTimingView()
                      : _buildIdleView(),
                ),
                
                // Recent contractions list
                if (!_isTiming && _contractions.isNotEmpty)
                  _buildRecentContractionsList(),
              ],
            ),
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
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                '宫缩统计',
                style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              if (_stats!.laborWarning != null)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                  decoration: BoxDecoration(
                    color: Colors.red[100],
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Row(
                    children: [
                      Icon(Icons.warning, size: 14, color: Colors.red[700]),
                      const SizedBox(width: 4),
                      Text(
                        '临产预警',
                        style: TextStyle(color: Colors.red[700], fontSize: 12),
                      ),
                    ],
                  ),
                ),
            ],
          ),
          const SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              _buildStatItem('总次数', '${_stats!.totalContractions}'),
              _buildStatItem('平均时长', '${(_stats!.averageDurationSeconds / 60).toStringAsFixed(0)}分'),
              _buildStatItem('平均间隔', '${(_stats!.averageIntervalSeconds / 60).toStringAsFixed(0)}分'),
            ],
          ),
          if (_stats!.patternDescription != null) ...[
            const SizedBox(height: 8),
            Center(
              child: Text(
                _stats!.patternDescription!,
                style: TextStyle(
                  color: _stats!.regularPattern ? Colors.green[700] : Colors.orange[700],
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ],
          if (_stats!.laborWarning != null) ...[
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
                      _stats!.laborWarning!,
                      style: TextStyle(color: Colors.red[900]),
                    ),
                  ),
                ],
              ),
            ),
          ],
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

  Widget _buildIdleView() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.pregnant_woman,
              size: 120,
              color: Theme.of(context).colorScheme.primary.withOpacity(0.3),
            ),
            const SizedBox(height: 32),
            Text(
              '准备记录宫缩',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 16),
            Text(
              '点击下方按钮开始记录一次宫缩',
              style: TextStyle(color: Colors.grey[600]),
            ),
            const SizedBox(height: 48),
            
            // Intensity selector
            Text(
              '选择强度 (1-10)',
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: List.generate(10, (index) {
                final intensity = index + 1;
                final isSelected = _selectedIntensity == intensity;
                return GestureDetector(
                  onTap: () => setState(() => _selectedIntensity = intensity),
                  child: Container(
                    margin: const EdgeInsets.symmetric(horizontal: 4),
                    width: 32,
                    height: 32,
                    decoration: BoxDecoration(
                      color: isSelected
                          ? _getIntensityColor(intensity)
                          : Colors.grey[200],
                      shape: BoxShape.circle,
                      border: Border.all(
                        color: isSelected ? Colors.white : Colors.grey,
                        width: 2,
                      ),
                    ),
                    child: Center(
                      child: Text(
                        '$intensity',
                        style: TextStyle(
                          color: isSelected ? Colors.white : Colors.grey[700],
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                  ),
                );
              }),
            ),
            const SizedBox(height: 16),
            Text(
              _getIntensityLabel(_selectedIntensity),
              style: TextStyle(color: Colors.grey[600]),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTimingView() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Text(
            '宫缩进行中',
            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
              color: Colors.red[600],
            ),
          ),
          const SizedBox(height: 32),
          
          // Duration display
          Container(
            width: 250,
            height: 250,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: Colors.red[50],
              border: Border.all(color: Colors.red[200]!, width: 4),
            ),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  _formatDuration(_currentDuration),
                  style: Theme.of(context).textTheme.displayLarge?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: Colors.red[700],
                    fontFeatures: const [FontFeature.tabularFigures()],
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  '持续时间',
                  style: TextStyle(color: Colors.grey[600]),
                ),
              ],
            ),
          ),
          
          const SizedBox(height: 48),
          
          // End button
          SizedBox(
            width: 200,
            height: 60,
            child: ElevatedButton(
              onPressed: _endContraction,
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.red[600],
                foregroundColor: Colors.white,
              ),
              child: const Text(
                '结束宫缩',
                style: TextStyle(fontSize: 18),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRecentContractionsList() {
    final recentContractions = _contractions.take(5).toList();
    
    return Container(
      height: 200,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            child: Text(
              '最近记录',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
          Expanded(
            child: ListView.builder(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              itemCount: recentContractions.length,
              itemBuilder: (context, index) {
                final c = recentContractions[index];
                return Card(
                  margin: const EdgeInsets.only(right: 12),
                  child: Padding(
                    padding: const EdgeInsets.all(12),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _formatDateTime(c.startTime),
                          style: const TextStyle(fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 8),
                        Text('时长：${_formatDuration(c.durationSeconds ?? 0)}'),
                        if (c.intervalSeconds != null)
                          Text('间隔：${_formatDuration(c.intervalSeconds!)}'),
                        if (c.intensity != null)
                          Container(
                            margin: const EdgeInsets.only(top: 8),
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                            decoration: BoxDecoration(
                              color: _getIntensityColor(c.intensity!),
                              borderRadius: BorderRadius.circular(12),
                            ),
                            child: Text(
                              '强度：${c.intensity}',
                              style: const TextStyle(color: Colors.white, fontSize: 12),
                            ),
                          ),
                      ],
                    ),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  Color _getIntensityColor(int intensity) {
    if (intensity <= 3) return Colors.green;
    if (intensity <= 6) return Colors.orange;
    return Colors.red;
  }

  String _getIntensityLabel(int intensity) {
    if (intensity <= 3) return '轻微 - 类似月经痛';
    if (intensity <= 6) return '中等 - 需要深呼吸';
    return '强烈 - 无法说话';
  }

  void _clearAllRecords() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('清空记录'),
        content: const Text('确定要清空所有宫缩记录吗？此操作不可恢复。'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('取消'),
          ),
          TextButton(
            onPressed: () {
              setState(() => _contractions = []);
              Navigator.pop(context);
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('已清空所有记录')),
              );
            },
            child: const Text('清空', style: TextStyle(color: Colors.red)),
          ),
        ],
      ),
    );
  }
}
