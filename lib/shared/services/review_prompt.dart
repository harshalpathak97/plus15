import 'package:in_app_review/in_app_review.dart';
import '../../data/datasources/local_storage.dart';

/// Ask for a Play rating only after real use, and rarely: two finished trips,
/// or routes planned on two different days (many people plan and walk without
/// starting live guidance).
bool shouldAskForReview({
  required int arrivals,
  required int asks,
  required DateTime? lastAsk,
  required DateTime now,
  int routeDays = 0,
}) =>
    (arrivals >= 2 || routeDays >= 2) &&
    asks < 3 &&
    (lastAsk == null || now.difference(lastAsk) >= const Duration(days: 90));

/// Counts a finished trip and maybe asks for a rating.
Future<void> countArrivalAndMaybeAsk(LocalStorage storage, {DateTime? now}) async {
  final arrivals = storage.getArrivals() + 1;
  await storage.setArrivals(arrivals);
  await _maybeAsk(storage, now ?? DateTime.now());
}

/// Counts the first planned route of each day and maybe asks for a rating.
Future<void> countRouteDayAndMaybeAsk(LocalStorage storage, {DateTime? now}) async {
  final at = now ?? DateTime.now();
  final day = at.year * 10000 + at.month * 100 + at.day;
  if (storage.getLastRouteDay() == day) return;
  await storage.setRouteDay(day, storage.getRouteDays() + 1);
  await _maybeAsk(storage, at);
}

/// Play limits how often the sheet appears and never says whether it did,
/// so only requests are counted.
Future<void> _maybeAsk(LocalStorage storage, DateTime at) async {
  final asks = storage.getReviewAsks();
  if (!shouldAskForReview(
      arrivals: storage.getArrivals(),
      routeDays: storage.getRouteDays(),
      asks: asks,
      lastAsk: storage.getReviewAskedAt(),
      now: at)) {
    return;
  }
  final review = InAppReview.instance;
  if (!await review.isAvailable()) return;
  await Future<void>.delayed(const Duration(milliseconds: 1500));
  await storage.setReviewAsked(asks + 1, at);
  await review.requestReview();
}
