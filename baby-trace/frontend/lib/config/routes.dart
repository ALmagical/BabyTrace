import 'package:go_router/go_router.dart';

import '../screens/login/login_screen.dart';
import '../screens/home/home_screen.dart';
import '../screens/pregnancy/pregnancy_screen.dart';
import '../screens/records/records_screen.dart';
import '../screens/records/weight_screen.dart';
import '../screens/records/checkup_screen.dart';
import '../screens/records/create_checkup_screen.dart';
import '../screens/records/kick_counter_screen.dart';
import '../screens/records/contraction_timer_screen.dart';
import '../screens/profile/profile_screen.dart';
import '../screens/reminders/reminders_screen.dart';
import '../screens/reminders/create_reminder_screen.dart';
import '../screens/reminders/checkup_plan_screen.dart';

class AppRouter {
  static final GoRouter router = GoRouter(
    initialLocation: '/login',
    routes: [
      GoRoute(
        path: '/login',
        name: 'login',
        builder: (context, state) => const LoginScreen(),
      ),
      GoRoute(
        path: '/home',
        name: 'home',
        builder: (context, state) => const HomeScreen(),
      ),
      GoRoute(
        path: '/pregnancy',
        name: 'pregnancy',
        builder: (context, state) => const PregnancyScreen(),
      ),
      GoRoute(
        path: '/records',
        name: 'records',
        builder: (context, state) => const RecordsScreen(),
      ),
      GoRoute(
        path: '/records/weight',
        name: 'weight',
        builder: (context, state) => const WeightScreen(),
      ),
      GoRoute(
        path: '/records/checkup',
        name: 'checkup',
        builder: (context, state) => const CheckupScreen(),
      ),
      GoRoute(
        path: '/records/checkup/create',
        name: 'checkup-create',
        builder: (context, state) => const CreateCheckupScreen(),
      ),
      GoRoute(
        path: '/records/kick-counter',
        name: 'kick-counter',
        builder: (context, state) => const KickCounterScreen(),
      ),
      GoRoute(
        path: '/records/contraction-timer',
        name: 'contraction-timer',
        builder: (context, state) => const ContractionTimerScreen(),
      ),
      GoRoute(
        path: '/profile',
        name: 'profile',
        builder: (context, state) => const ProfileScreen(),
      ),
      // Reminder routes
      GoRoute(
        path: '/reminders',
        name: 'reminders',
        builder: (context, state) => const RemindersScreen(),
      ),
      GoRoute(
        path: '/reminders/create',
        name: 'reminders-create',
        builder: (context, state) {
          final pregnancyId = state.uri.queryParameters['pregnancy_id'];
          return CreateReminderScreen(pregnancyId: pregnancyId);
        },
      ),
      GoRoute(
        path: '/pregnancy/:pregnancyId/checkup-plan',
        name: 'checkup-plan',
        builder: (context, state) {
          final pregnancyId = state.pathParameters['pregnancyId']!;
          return CheckupPlanScreen(pregnancyId: pregnancyId);
        },
      ),
    ],
  );
}
