import 'package:share_plus/share_plus.dart';
import '../../core/constants/app_constants.dart';

/// Play link tagged so Play Console can tell installs from shares apart.
String sharePlayUrl(String medium) =>
    '${AppConstants.playStoreUrl}&referrer=utm_source%3Dapp_share%26utm_medium%3D$medium';

/// "Bankers Hall → The Bow on the +15: 757 m, 6 bridges, all indoors."
String routeShareText({
  required String? from,
  required String to,
  required double lengthM,
  required int bridges,
  required bool usesStreet,
}) {
  final b = bridges == 1 ? '1 bridge' : '$bridges bridges';
  final where = usesStreet ? 'mostly indoors' : 'all indoors';
  final trip = from == null ? 'To $to' : '$from → $to';
  return '$trip on the Calgary +15: ${lengthM.round()} m, $b, $where.\n'
      'Plus 15 names every bridge on the way: ${sharePlayUrl('route')}';
}

String appShareText() =>
    'Plus 15: indoor routes through the Calgary +15 skywalk that name every bridge. '
    'Free for Android: ${sharePlayUrl('app')}';

Future<void> shareText(String text) =>
    SharePlus.instance.share(ShareParams(text: text, subject: 'Plus 15'));
