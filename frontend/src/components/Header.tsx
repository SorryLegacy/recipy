import React from 'react';
import { Layout, Menu, Typography, Space } from 'antd';
import { Link, useLocation } from 'react-router-dom';
import { HomeOutlined, PlusOutlined, BookOutlined, UserOutlined } from '@ant-design/icons';
import LoginButton from './LoginButton';

const { Header: AntHeader } = Layout;
const { Title } = Typography;

const Header: React.FC = () => {
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: <Link to="/">Home</Link>,
    },
    {
      key: '/recipes',
      icon: <BookOutlined />,
      label: <Link to="/recipes">Recipes</Link>,
    },
    {
      key: '/recipes/new',
      icon: <PlusOutlined />,
      label: <Link to="/recipes/new">Add Recipe</Link>,
    },
    {
      key: '/auth',
      icon: <UserOutlined />,
      label: <Link to="/auth">Auth Status</Link>,
    },
  ];

  return (
    <AntHeader style={{ position: 'fixed', zIndex: 1, width: '100%' }}>
      <div style={{ float: 'left', marginRight: 24 }}>
        <Title level={3} style={{ color: 'white', margin: 0, lineHeight: '64px' }}>
          Recipe Finder
        </Title>
      </div>
      <Menu
        theme="dark"
        mode="horizontal"
        selectedKeys={[location.pathname]}
        items={menuItems}
        style={{ lineHeight: '64px', flex: 1 }}
      />
      <div style={{ float: 'right', marginLeft: 24 }}>
        <LoginButton />
      </div>
    </AntHeader>
  );
};

export default Header;
