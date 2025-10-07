import React, { useState } from 'react';
import { Button, Card, Typography, Space, Avatar, Dropdown, Menu, message, Modal } from 'antd';
import { UserOutlined, LoginOutlined, LogoutOutlined, SettingOutlined } from '@ant-design/icons';
import { useAuth } from '../hooks/useAuth';
import LoginForm from './LoginForm';

const { Text, Title } = Typography;

interface LoginButtonProps {
  style?: React.CSSProperties;
}

const LoginButton: React.FC<LoginButtonProps> = ({ style }) => {
  const { isAuthenticated, user, isLoading, login, logout } = useAuth();
  const [isLoginModalVisible, setIsLoginModalVisible] = useState(false);
  const [isLoggingIn, setIsLoggingIn] = useState(false);

  const handleLogin = async (username: string, password: string) => {
    setIsLoggingIn(true);
    try {
      await login(username, password);
      setIsLoginModalVisible(false);
      message.success('Успешный вход в систему!');
    } catch (error) {
      message.error('Ошибка входа в систему');
    } finally {
      setIsLoggingIn(false);
    }
  };

  const showLoginModal = () => {
    setIsLoginModalVisible(true);
  };

  const handleLogout = async () => {
    try {
      await logout();
      message.success('Вы успешно вышли из системы');
    } catch (error) {
      message.error('Ошибка выхода из системы');
    }
  };

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: 'Профиль',
      onClick: () => {
        // TODO: Navigate to profile page
        message.info('Профиль пользователя (в разработке)');
      },
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: 'Настройки',
      onClick: () => {
        // TODO: Navigate to settings page
        message.info('Настройки (в разработке)');
      },
    },
    {
      type: 'divider' as const,
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: 'Выйти',
      onClick: handleLogout,
    },
  ];

  if (isLoading) {
    return (
      <Button loading style={style}>
        Загрузка...
      </Button>
    );
  }

  if (isAuthenticated && user) {
    return (
      <Dropdown
        menu={{ items: userMenuItems }}
        placement="bottomRight"
        arrow
      >
        <Button
          type="text"
          style={{
            ...style,
            height: 'auto',
            padding: '8px 12px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
          }}
        >
          <Avatar size="small" icon={<UserOutlined />} />
          <Space direction="vertical" size={0}>
            <Text strong style={{ color: 'white', fontSize: '12px' }}>
              {user.username}
            </Text>
            {user.email && (
              <Text style={{ color: 'rgba(255, 255, 255, 0.65)', fontSize: '10px' }}>
                {user.email}
              </Text>
            )}
          </Space>
        </Button>
      </Dropdown>
    );
  }

  return (
    <>
      <Button
        type="primary"
        icon={<LoginOutlined />}
        onClick={showLoginModal}
        style={style}
      >
        Войти
      </Button>
      
      <Modal
        title="Вход в систему"
        open={isLoginModalVisible}
        onCancel={() => setIsLoginModalVisible(false)}
        footer={null}
        width={500}
      >
        <LoginForm 
          onLogin={handleLogin} 
          loading={isLoggingIn}
        />
      </Modal>
    </>
  );
};

export default LoginButton;
