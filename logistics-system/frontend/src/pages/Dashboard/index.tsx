import { Card, Col, Row, Statistic, Typography } from 'antd'
import {
  TeamOutlined,
  InboxOutlined,
  DropboxOutlined,
  SwapOutlined,
} from '@ant-design/icons'
import './index.css'

const { Title } = Typography

const Dashboard = () => {
  return (
    <div className="dashboard">
      <Title level={2}>系统概览</Title>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="编制总数"
              value={15}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="装备种类"
              value={32}
              prefix={<InboxOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="库存总数"
              value={1285}
              prefix={<DropboxOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="待处理申请"
              value={5}
              prefix={<SwapOutlined />}
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24} lg={16}>
          <Card title="最近流转记录" extra={<a href="/transfers">查看全部</a>}>
            <p style={{ padding: 48, textAlign: 'center', color: '#999' }}>
              暂无数据
            </p>
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="快捷操作">
            <div className="quick-actions">
              <a href="/transfers/new" className="quick-action-item">
                创建申请
              </a>
              <a href="/transfers?status=PENDING" className="quick-action-item">
                待审批申请
              </a>
              <a href="/inventory" className="quick-action-item">
                库存管理
              </a>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default Dashboard
