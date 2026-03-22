class PregnancyMilestone {
  final int week;
  final String title;
  final String description;
  final String? babySizeComparison;
  final int? babyLengthCm;
  final int? babyWeightGrams;
  final String? developmentHighlights;
  final String? momChanges;
  final String? checkupReminders;

  PregnancyMilestone({
    required this.week,
    required this.title,
    required this.description,
    this.babySizeComparison,
    this.babyLengthCm,
    this.babyWeightGrams,
    this.developmentHighlights,
    this.momChanges,
    this.checkupReminders,
  });

  factory PregnancyMilestone.fromJson(Map<String, dynamic> json) {
    return PregnancyMilestone(
      week: json['week'],
      title: json['title'],
      description: json['description'],
      babySizeComparison: json['baby_size_comparison'],
      babyLengthCm: json['baby_length_cm'],
      babyWeightGrams: json['baby_weight_grams'],
      developmentHighlights: json['development_highlights'],
      momChanges: json['mom_changes'],
      checkupReminders: json['checkup_reminders'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'week': week,
      'title': title,
      'description': description,
      'baby_size_comparison': babySizeComparison,
      'baby_length_cm': babyLengthCm,
      'baby_weight_grams': babyWeightGrams,
      'development_highlights': developmentHighlights,
      'mom_changes': momChanges,
      'checkup_reminders': checkupReminders,
    };
  }

  /// Get baby size description
  String get babySizeDescription {
    if (babySizeComparison != null) {
      return '宝宝现在大约有${babySizeComparison}那么大';
    }
    return '';
  }

  /// Get formatted size info
  String get sizeInfo {
    List<String> parts = [];
    if (babyLengthCm != null) {
      parts.add('身长约${babyLengthCm}cm');
    }
    if (babyWeightGrams != null) {
      parts.add('体重约${babyWeightGrams}g');
    }
    return parts.join(' · ');
  }
}
