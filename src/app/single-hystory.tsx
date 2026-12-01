import 'moment/locale/hy-am';
import 'moment/locale/ru';
import { useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Image,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { LinearGradient } from 'expo-linear-gradient';
import { router, useLocalSearchParams } from 'expo-router';
import { useTranslation } from 'react-i18next';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import moment from 'moment';
import { isAxiosError } from 'axios';
import Api, { API_URL } from '@src/Api';
import { Recognition } from '@src/types/recognition';

export default function SingleHistoryRoute() {
  const { id } = useLocalSearchParams<{ id?: string | string[] }>();
  const recognitionId = Array.isArray(id) ? id[0] : id;
  return <SingleHistoryScreen key={recognitionId ?? ''} recognitionId={recognitionId}/>;
}

function SingleHistoryScreen({ recognitionId }: { recognitionId?: string }) {
  const { t, i18n } = useTranslation();
  const insets = useSafeAreaInsets();
  const [recognition, setRecognition] = useState<Recognition | null>(null);
  const [loading, setLoading] = useState(!!recognitionId);
  const [error, setError] = useState<'notFound' | 'loadError' | null>(recognitionId ? null : 'notFound');
  const [attempt, setAttempt] = useState(0);
  const [imageFailed, setImageFailed] = useState(false);
  const [imageLoading, setImageLoading] = useState(true);
  const language = (i18n.resolvedLanguage || i18n.language).split('-')[0];
  const dateLocale = language === 'hy' ? 'hy-am' : language === 'ru' ? 'ru' : 'en';

  useEffect(() => {
    let active = true;
    if (!recognitionId) return;

    Api.getRecognition(recognitionId)
      .then(({ data }) => {
        if (active) setRecognition(data.recognition);
      })
      .catch((reason: unknown) => {
        if (!active) return;
        setError(isAxiosError(reason) && reason.response?.status === 404
          ? 'notFound' : 'loadError');
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [recognitionId, attempt]);

  const goBack = () => {
    if (router.canGoBack()) router.back();
    else router.replace('/(tabs)/history');
  };
  const imageUrl = recognition?.imageUrl
    ? (/^https?:\/\//i.test(recognition.imageUrl)
      ? recognition.imageUrl : `${API_URL}${recognition.imageUrl}`)
    : null;
  const confidence = Math.round(Math.min(1, Math.max(0, recognition?.confidence ?? 0)) * 100);
  const date = moment(recognition?.createdAt).locale(dateLocale);

  return (
    <LinearGradient colors={['#0f172a', '#1e293b', '#334155']} style={styles.container}>
      <View style={[styles.header, { paddingTop: insets.top + 16 }]}>
        <TouchableOpacity
          onPress={goBack}
          style={styles.backButton}
          accessibilityRole="button"
          accessibilityLabel={t('historyDetail.back')}
          hitSlop={8}
        >
          <Ionicons name="arrow-back" size={24} color="#f8fafc"/>
        </TouchableOpacity>
        <Text style={styles.headerTitle}>{t('historyDetail.title')}</Text>
      </View>

      {loading ? (
        <View style={styles.centered}>
          <ActivityIndicator size="large" color="#38bdf8"/>
          <Text style={styles.stateText}>{t('historyDetail.loading')}</Text>
        </View>
      ) : error || !recognition ? (
        <View style={styles.centered}>
          <View style={styles.stateIcon}>
            <Ionicons name={error === 'notFound' ? 'search-outline' : 'cloud-offline-outline'} size={36}
                      color="#38bdf8"/>
          </View>
          <Text style={styles.stateTitle}>{t(`historyDetail.${error ?? 'notFound'}`)}</Text>
          {error === 'loadError' && (
            <TouchableOpacity style={styles.retryButton} onPress={() => {
              setError(null);
              setLoading(true);
              setAttempt(value => value + 1);
            }} accessibilityRole="button">
              <Ionicons name="refresh" size={18} color="#0f172a"/>
              <Text style={styles.retryText}>{t('historyDetail.retry')}</Text>
            </TouchableOpacity>
          )}
        </View>
      ) : (
        <ScrollView
          showsVerticalScrollIndicator={false}
          contentContainerStyle={[styles.content, { paddingBottom: insets.bottom + 28 }]}
        >
          <View style={styles.imageCard}>
            {imageUrl && !imageFailed ? (
              <>
                <Image
                  source={{ uri: imageUrl }}
                  style={styles.image}
                  resizeMode="contain"
                  accessibilityLabel={recognition.name}
                  onLoadStart={() => setImageLoading(true)}
                  onLoadEnd={() => setImageLoading(false)}
                  onError={() => setImageFailed(true)}
                />
                {imageLoading && <ActivityIndicator style={StyleSheet.absoluteFill} size="large" color="#38bdf8"/>}
              </>
            ) : (
              <View style={styles.imagePlaceholder}>
                <Ionicons name="image-outline" size={58} color="#38bdf8"/>
                <Text style={styles.stateText}>{t('historyDetail.noImage')}</Text>
              </View>
            )}
          </View>

          <View style={styles.detailsCard}>
            <View style={styles.labelRow}>
              <Ionicons name="scan-outline" size={18} color="#38bdf8"/>
              <Text style={styles.eyebrow}>{t('historyDetail.object')}</Text>
            </View>
            <Text style={styles.objectName} selectable>{recognition.name}</Text>

            <View style={styles.confidenceRow}>
              <Text style={styles.label}>{t('historyDetail.confidence')}</Text>
              <Text style={styles.confidence}>{confidence}%</Text>
            </View>
            <View style={styles.track}>
              <View style={[styles.progress, { width: `${confidence}%` }]}/>
            </View>

            <View style={styles.dateRow}>
              <View style={styles.dateIcon}>
                <Ionicons name="calendar-outline" size={22} color="#38bdf8"/>
              </View>
              <View style={styles.dateContent}>
                <Text style={styles.label}>{t('historyDetail.date')}</Text>
                <Text style={styles.dateValue}>{date.format('D MMMM YYYY')}</Text>
              </View>
              <View style={styles.timeBadge}>
                <Ionicons name="time-outline" size={15} color="#94a3b8"/>
                <Text style={styles.time}>{date.format('HH:mm')}</Text>
              </View>
            </View>
          </View>
        </ScrollView>
      )}
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 14,
    paddingHorizontal: 20,
    paddingBottom: 10
  },
  backButton: {
    width: 46,
    height: 46,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(15, 23, 42, 0.75)',
    borderWidth: 1,
    borderColor: 'rgba(56, 189, 248, 0.2)'
  },
  headerTitle: {
    flex: 1,
    color: '#f8fafc',
    fontSize: 20,
    fontWeight: '700'
  },
  content: {
    paddingHorizontal: 20,
    gap: 20
  },
  imageCard: {
    width: '100%',
    aspectRatio: 0.9,
    maxHeight: 480,
    overflow: 'hidden',
    borderRadius: 24,
    backgroundColor: '#0f172a',
    borderWidth: 1,
    borderColor: 'rgba(56, 189, 248, 0.2)'
  },
  image: {
    width: '100%',
    height: '100%'
  },
  imagePlaceholder: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24
  },
  detailsCard: {
    padding: 22,
    borderRadius: 24,
    backgroundColor: 'rgba(15, 23, 42, 0.9)',
    borderWidth: 1,
    borderColor: 'rgba(56, 189, 248, 0.15)'
  },
  labelRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8
  },
  eyebrow: {
    color: '#94a3b8',
    fontSize: 13,
    flexShrink: 1
  },
  objectName: {
    color: '#f8fafc',
    fontSize: 28,
    fontWeight: '700',
    lineHeight: 38,
    marginTop: 10,
    marginBottom: 24
  },
  confidenceRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 12
  },
  label: {
    color: '#94a3b8',
    fontSize: 13,
    flexShrink: 1
  },
  confidence: {
    color: '#38bdf8',
    fontSize: 23,
    fontWeight: '700'
  },
  track: {
    height: 7,
    borderRadius: 4,
    backgroundColor: '#334155',
    overflow: 'hidden',
    marginTop: 12
  },
  progress: {
    height: '100%',
    borderRadius: 4,
    backgroundColor: '#38bdf8'
  },
  dateRow: {
    flexDirection: 'row',
    alignItems: 'center',
    flexWrap: 'wrap',
    gap: 12,
    marginTop: 24,
    paddingTop: 22,
    borderTopWidth: 1,
    borderTopColor: 'rgba(148, 163, 184, 0.15)'
  },
  dateIcon: {
    width: 44,
    height: 44,
    borderRadius: 14,
    backgroundColor: 'rgba(56, 189, 248, 0.1)',
    alignItems: 'center',
    justifyContent: 'center'
  },
  dateContent: {
    flex: 1,
    minWidth: 120,
    gap: 5
  },
  dateValue: {
    color: '#e2e8f0',
    fontSize: 15,
    fontWeight: '500'
  },
  timeBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    backgroundColor: '#1e293b',
    padding: 9,
    borderRadius: 10
  },
  time: {
    color: '#e2e8f0',
    fontSize: 13,
    fontWeight: '600'
  },
  centered: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 32
  },
  stateIcon: {
    padding: 22,
    borderRadius: 26,
    backgroundColor: 'rgba(56, 189, 248, 0.1)'
  },
  stateTitle: {
    color: '#f8fafc',
    fontSize: 19,
    fontWeight: '600',
    textAlign: 'center',
    marginTop: 20,
    lineHeight: 28
  },
  stateText: {
    color: '#94a3b8',
    textAlign: 'center',
    marginTop: 16,
    fontSize: 14,
    lineHeight: 22
  },
  retryButton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingHorizontal: 22,
    paddingVertical: 13,
    marginTop: 24,
    backgroundColor: '#38bdf8',
    borderRadius: 14
  },
  retryText: {
    color: '#0f172a',
    fontSize: 15,
    fontWeight: '700'
  },
});
