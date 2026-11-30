import 'package:flutter_test/flutter_test.dart';
import 'package:plus15_navigator/shared/services/review_prompt.dart';
import 'package:plus15_navigator/shared/services/share_text.dart';

void main() {
  final now = DateTime(2026, 11, 1);
  bool ask({int arrivals = 2, int routeDays = 0, int asks = 0, DateTime? last}) =>
      shouldAskForReview(
          arrivals: arrivals, routeDays: routeDays, asks: asks, lastAsk: last, now: now);

  test('not until the second finished trip', () {
    expect(ask(arrivals: 1), isFalse);
    expect(ask(arrivals: 2), isTrue);
  });

  test('or routes planned on two different days', () {
    expect(ask(arrivals: 0, routeDays: 1), isFalse);
    expect(ask(arrivals: 0, routeDays: 2), isTrue);
  });

  test('share text names the trip and tags the Play link', () {
    final t = routeShareText(
        from: 'Bankers Hall', to: 'The Bow', lengthM: 756.6, bridges: 6, usesStreet: false);
    expect(t, startsWith('Bankers Hall → The Bow on the Calgary +15: 757 m, 6 bridges, all indoors.'));
    expect(t, contains('utm_source%3Dapp_share'));
    expect(routeShareText(from: null, to: 'The Bow', lengthM: 100, bridges: 1, usesStreet: true),
        startsWith('To The Bow on the Calgary +15: 100 m, 1 bridge, mostly indoors.'));
  });

  test('at most once every 90 days', () {
    expect(ask(asks: 1, last: now.subtract(const Duration(days: 89))), isFalse);
    expect(ask(asks: 1, last: now.subtract(const Duration(days: 90))), isTrue);
  });

  test('never more than three times', () {
    expect(ask(asks: 2, last: DateTime(2025)), isTrue);
    expect(ask(asks: 3, last: DateTime(2025)), isFalse);
  });
}
