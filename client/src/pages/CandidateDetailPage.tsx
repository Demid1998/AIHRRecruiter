import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { candidatesAPI } from '../services/api'
import { format } from 'date-fns'
import { ru } from 'date-fns/locale'
import { ArrowLeft, Calendar, Mail, X, CheckCircle, Clock, AlertCircle } from 'lucide-react'

export default function CandidateDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showInviteModal, setShowInviteModal] = useState(false)
  const [meetingDatetime, setMeetingDatetime] = useState('')
  
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  const { data: candidate, isLoading } = useQuery({
    queryKey: ['candidate', id],
    queryFn: () => candidatesAPI.getDetail(parseInt(id!)),
    enabled: !!id,
  })

  const inviteMutation = useMutation({
    mutationFn: (data: { meeting_datetime: string; duration_min: number; calendar_user_id: number }) =>
      candidatesAPI.invite(parseInt(id!), data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidate', id] })
      setShowInviteModal(false)
      alert('Приглашение отправлено!')
    },
  })

  const rejectMutation = useMutation({
    mutationFn: () => candidatesAPI.reject(parseInt(id!)),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidate', id] })
      alert('Кандидат отклонен')
    },
  })

  const updateStatusMutation = useMutation({
    mutationFn: (status: string) => candidatesAPI.updateStatus(parseInt(id!), status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidate', id] })
    },
  })

  const handleInvite = () => {
    if (!meetingDatetime) {
      alert('Выберите дату и время')
      return
    }
    
    inviteMutation.mutate({
      meeting_datetime: new Date(meetingDatetime).toISOString(),
      duration_min: 60,
      calendar_user_id: user.id,
    })
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
          <p className="mt-4 text-gray-600">Загрузка...</p>
        </div>
      </div>
    )
  }

  if (!candidate) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900">Кандидат не найден</h2>
          <button
            onClick={() => navigate('/')}
            className="mt-4 text-primary-600 hover:text-primary-800"
          >
            Вернуться к списку
          </button>
        </div>
      </div>
    )
  }

  const aiReport = candidate.ai_report || {}
  const parsedResume = candidate.parsed_resume || {}
  const interview = candidate.interview_json || {}

  const getLevelBadge = (level: string) => {
    const badges: Record<string, string> = {
      Junior: 'bg-green-100 text-green-800',
      Middle: 'bg-blue-100 text-blue-800',
      Senior: 'bg-purple-100 text-purple-800',
    }
    return badges[level] || 'bg-gray-100 text-gray-800'
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <button
            onClick={() => navigate('/')}
            className="flex items-center text-primary-600 hover:text-primary-800 mb-2"
          >
            <ArrowLeft size={20} className="mr-2" />
            Назад к списку
          </button>
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{candidate.name || 'Кандидат'}</h1>
              <p className="text-sm text-gray-600">{candidate.role_applied}</p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setShowInviteModal(true)}
                disabled={candidate.status === 'invited'}
                className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Calendar size={16} className="mr-2" />
                Пригласить
              </button>
              <button
                onClick={() => rejectMutation.mutate()}
                disabled={candidate.status === 'rejected'}
                className="flex items-center px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <X size={16} className="mr-2" />
                Отклонить
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Candidate Info */}
          <div className="lg:col-span-1 space-y-6">
            {/* Status Card */}
            <div className="bg-white shadow rounded-lg p-6">
              <h2 className="text-lg font-semibold mb-4">Статус</h2>
              <select
                value={candidate.status}
                onChange={(e) => updateStatusMutation.mutate(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="new">Новый</option>
                <option value="screening">Проверка</option>
                <option value="invited">Приглашен</option>
                <option value="rejected">Отклонен</option>
                <option value="hired">Принят</option>
                <option value="on_hold">В ожидании</option>
              </select>
              <div className="mt-4 text-sm text-gray-600">
                <p>Дата подачи: {format(new Date(candidate.created_at), 'dd MMM yyyy', { locale: ru })}</p>
                {candidate.meeting_datetime && (
                  <p className="mt-2">Встреча: {format(new Date(candidate.meeting_datetime), 'dd MMM yyyy, HH:mm', { locale: ru })}</p>
                )}
              </div>
            </div>

            {/* Contact Info */}
            <div className="bg-white shadow rounded-lg p-6">
              <h2 className="text-lg font-semibold mb-4">Контакты</h2>
              <div className="space-y-2 text-sm">
                {candidate.email && (
                  <p className="flex items-center text-gray-700">
                    <Mail size={16} className="mr-2 text-gray-400" />
                    {candidate.email}
                  </p>
                )}
                {candidate.telegram_id && (
                  <p className="text-gray-700">Telegram ID: {candidate.telegram_id}</p>
                )}
              </div>
            </div>

            {/* Resume Info */}
            {parsedResume.experience_years !== undefined && (
              <div className="bg-white shadow rounded-lg p-6">
                <h2 className="text-lg font-semibold mb-4">Резюме</h2>
                <div className="space-y-2 text-sm text-gray-700">
                  <p>Опыт: {parsedResume.experience_years} лет</p>
                  {parsedResume.skills && parsedResume.skills.length > 0 && (
                    <div>
                      <p className="font-medium mb-2">Навыки:</p>
                      <div className="flex flex-wrap gap-2">
                        {parsedResume.skills.map((skill: string, idx: number) => (
                          <span key={idx} className="px-2 py-1 bg-blue-50 text-blue-700 rounded text-xs">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* Right Column - AI Report & Interview */}
          <div className="lg:col-span-2 space-y-6">
            {/* AI Report */}
            {aiReport.level && (
              <div className="bg-white shadow rounded-lg p-6">
                <h2 className="text-xl font-semibold mb-4">AI Оценка</h2>
                <div className="grid grid-cols-2 gap-4 mb-6">
                  <div>
                    <p className="text-sm text-gray-600 mb-2">Уровень</p>
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold ${getLevelBadge(aiReport.level)}`}>
                      {aiReport.level}
                    </span>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600 mb-2">Уверенность</p>
                    <div className="flex items-center">
                      <div className="flex-1 bg-gray-200 rounded-full h-2 mr-2">
                        <div
                          className="bg-primary-600 h-2 rounded-full"
                          style={{ width: `${(aiReport.confidence || 0) * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-sm font-medium">{Math.round((aiReport.confidence || 0) * 100)}%</span>
                    </div>
                  </div>
                </div>

                {aiReport.recommendation && (
                  <div className="mb-6 p-4 bg-blue-50 rounded-lg">
                    <p className="text-sm font-medium text-blue-900 mb-2">Рекомендация</p>
                    <p className="text-sm text-blue-800">{aiReport.recommendation}</p>
                  </div>
                )}

                <div className="grid grid-cols-2 gap-6">
                  {aiReport.skills && aiReport.skills.length > 0 && (
                    <div>
                      <h3 className="text-sm font-semibold text-gray-900 mb-2 flex items-center">
                        <CheckCircle size={16} className="mr-2 text-green-600" />
                        Hard Skills
                      </h3>
                      <ul className="text-sm text-gray-700 space-y-1">
                        {aiReport.skills.map((skill: string, idx: number) => (
                          <li key={idx} className="flex items-start">
                            <span className="mr-2">•</span>
                            <span>{skill}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {aiReport.soft_skills && aiReport.soft_skills.length > 0 && (
                    <div>
                      <h3 className="text-sm font-semibold text-gray-900 mb-2 flex items-center">
                        <CheckCircle size={16} className="mr-2 text-blue-600" />
                        Soft Skills
                      </h3>
                      <ul className="text-sm text-gray-700 space-y-1">
                        {aiReport.soft_skills.map((skill: string, idx: number) => (
                          <li key={idx} className="flex items-start">
                            <span className="mr-2">•</span>
                            <span>{skill}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Interview Transcript */}
            {interview.transcript && interview.transcript.length > 0 && (
              <div className="bg-white shadow rounded-lg p-6">
                <h2 className="text-xl font-semibold mb-4">Транскрипт интервью</h2>
                <div className="space-y-4">
                  {interview.transcript.map((item: any, idx: number) => (
                    <div key={idx} className="border-l-4 border-primary-200 pl-4 py-2">
                      <p className="text-sm font-medium text-gray-900 mb-1">{item.q}</p>
                      <p className="text-sm text-gray-700">{item.a}</p>
                      {item.ts && (
                        <p className="text-xs text-gray-500 mt-1">
                          {format(new Date(item.ts), 'HH:mm', { locale: ru })}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Invite Modal */}
      {showInviteModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full">
            <h3 className="text-lg font-semibold mb-4">Назначить интервью</h3>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Дата и время
              </label>
              <input
                type="datetime-local"
                value={meetingDatetime}
                onChange={(e) => setMeetingDatetime(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <div className="flex gap-2 justify-end">
              <button
                onClick={() => setShowInviteModal(false)}
                className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200"
              >
                Отмена
              </button>
              <button
                onClick={handleInvite}
                disabled={inviteMutation.isPending}
                className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
              >
                {inviteMutation.isPending ? 'Отправка...' : 'Отправить приглашение'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
