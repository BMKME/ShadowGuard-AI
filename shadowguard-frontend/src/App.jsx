import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Shield, AlertTriangle, Users, Activity, Settings, CreditCard } from 'lucide-react'
import './App.css'

function App() {
  const [dashboardData, setDashboardData] = useState({
    totalUsers: 0,
    activePolicies: 0,
    riskAlerts: 0,
    aiInteractions: 0
  })

  const [recentActivity, setRecentActivity] = useState([])

  useEffect(() => {
    // Simulate fetching dashboard data
    setDashboardData({
      totalUsers: 1247,
      activePolicies: 23,
      riskAlerts: 8,
      aiInteractions: 15420
    })

    setRecentActivity([
      { id: 1, type: 'policy_violation', message: 'High-risk prompt detected in ChatGPT', time: '2 minutes ago', severity: 'high' },
      { id: 2, type: 'data_redaction', message: 'PII redacted from Claude interaction', time: '5 minutes ago', severity: 'medium' },
      { id: 3, type: 'policy_created', message: 'New GDPR compliance policy created', time: '1 hour ago', severity: 'low' },
      { id: 4, type: 'subscription_updated', message: 'User upgraded to Professional plan', time: '2 hours ago', severity: 'low' }
    ])
  }, [])

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'bg-red-100 text-red-800'
      case 'medium': return 'bg-yellow-100 text-yellow-800'
      case 'low': return 'bg-green-100 text-green-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <Shield className="h-8 w-8 text-blue-600 mr-3" />
              <h1 className="text-2xl font-bold text-gray-900">ShadowGuard</h1>
              <Badge variant="outline" className="ml-3">Enterprise AI Security</Badge>
            </div>
            <nav className="flex space-x-4">
              <Button variant="ghost" size="sm">
                <Activity className="h-4 w-4 mr-2" />
                Dashboard
              </Button>
              <Button variant="ghost" size="sm">
                <Settings className="h-4 w-4 mr-2" />
                Policies
              </Button>
              <Button variant="ghost" size="sm">
                <Users className="h-4 w-4 mr-2" />
                Users
              </Button>
              <Button variant="ghost" size="sm">
                <CreditCard className="h-4 w-4 mr-2" />
                Billing
              </Button>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Users</CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{dashboardData.totalUsers.toLocaleString()}</div>
              <p className="text-xs text-muted-foreground">+12% from last month</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Policies</CardTitle>
              <Shield className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{dashboardData.activePolicies}</div>
              <p className="text-xs text-muted-foreground">Protecting against shadow AI</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Risk Alerts</CardTitle>
              <AlertTriangle className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-red-600">{dashboardData.riskAlerts}</div>
              <p className="text-xs text-muted-foreground">Requires attention</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">AI Interactions</CardTitle>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{dashboardData.aiInteractions.toLocaleString()}</div>
              <p className="text-xs text-muted-foreground">Monitored today</p>
            </CardContent>
          </Card>
        </div>

        {/* Recent Activity */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>
              Latest security events and policy enforcement actions
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentActivity.map((activity) => (
                <div key={activity.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <div className="flex-shrink-0">
                      {activity.type === 'policy_violation' && <AlertTriangle className="h-5 w-5 text-red-500" />}
                      {activity.type === 'data_redaction' && <Shield className="h-5 w-5 text-yellow-500" />}
                      {activity.type === 'policy_created' && <Settings className="h-5 w-5 text-green-500" />}
                      {activity.type === 'subscription_updated' && <CreditCard className="h-5 w-5 text-blue-500" />}
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">{activity.message}</p>
                      <p className="text-xs text-gray-500">{activity.time}</p>
                    </div>
                  </div>
                  <Badge className={getSeverityColor(activity.severity)}>
                    {activity.severity}
                  </Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Call to Action */}
        <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-medium text-blue-900">Protect Against Shadow AI</h3>
              <p className="text-blue-700 mt-1">
                ShadowGuard provides comprehensive protection against unauthorized AI usage and data leakage.
              </p>
            </div>
            <Button className="bg-blue-600 hover:bg-blue-700">
              Configure Policies
            </Button>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
