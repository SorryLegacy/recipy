import React from 'react';
import { Card, Typography, Space, Tag } from 'antd';
import { UserOutlined, InfoCircleOutlined } from '@ant-design/icons';
import { useAuth } from '../hooks/useAuth';

const { Text, Title } = Typography;

interface AuthStatusProps {
  style?: React.CSSProperties;
}

const AuthStatus: React.FC<AuthStatusProps> = ({ style }) => {
  const { isAuthenticated, user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <Card style={style} loading>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Title level={4}>Статус аутентификации</Title>
          <Text>Загрузка...</Text>
        </Space>
      </Card>
    );
  }

  if (!isAuthenticated) {
    return (
      <Card style={style}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Title level={4}>
            <InfoCircleOutlined style={{ marginRight: 8 }} />
            Статус аутентификации
          </Title>
          <Text type="secondary">
            Вы не авторизованы. Используйте кнопку "Войти" в верхнем меню для входа в систему.
          </Text>
        </Space>
      </Card>
    );
  }

  if (!user) {
    return (
      <Card style={style}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Title level={4}>Статус аутентификации</Title>
          <Text type="warning">Ошибка загрузки данных пользователя</Text>
        </Space>
      </Card>
    );
  }

  return (
    <Card style={style}>
      <Space direction="vertical" style={{ width: '100%' }}>
        <Title level={4}>
          <UserOutlined style={{ marginRight: 8 }} />
          Статус аутентификации
        </Title>
        
        <Space direction="vertical" size="small" style={{ width: '100%' }}>
          <div>
            <Text strong>Пользователь: </Text>
            <Text>{user.username}</Text>
          </div>
          
          {user.email && (
            <div>
              <Text strong>Email: </Text>
              <Text>{user.email}</Text>
            </div>
          )}
          
          <div>
            <Text strong>ID: </Text>
            <Text code>{user.id}</Text>
          </div>
          
          {user.roles.length > 0 && (
            <div>
              <Text strong>Роли: </Text>
              <Space wrap>
                {user.roles.map((role) => (
                  <Tag key={role} color="blue">
                    {role}
                  </Tag>
                ))}
              </Space>
            </div>
          )}
        </Space>
      </Space>
    </Card>
  );
};

export default AuthStatus;
