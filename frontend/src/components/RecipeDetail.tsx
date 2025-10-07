import React, { useState, useEffect } from 'react';
import {
  Card,
  Typography,
  Row,
  Col,
  Tag,
  Space,
  Button,
  Spin,
  message,
  Divider,
  Image,
} from 'antd';
import { EditOutlined, DeleteOutlined, ArrowLeftOutlined } from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { Recipe } from '../types';
import { recipeService } from '../services/api';
import { useAuth } from '../hooks/useAuth';

const { Title, Paragraph, Text } = Typography;

const RecipeDetail: React.FC = () => {
  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [loading, setLoading] = useState(true);
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { hasRole } = useAuth();

  useEffect(() => {
    if (id) {
      loadRecipe(id);
    }
  }, [id]);

  const loadRecipe = async (recipeId: string) => {
    try {
      setLoading(true);
      const data = await recipeService.getRecipe(recipeId);
      setRecipe(data);
    } catch (error) {
      message.error('Failed to load recipe');
      navigate('/recipes');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!recipe) return;

    try {
      await recipeService.deleteRecipe(recipe.id);
      message.success('Recipe deleted successfully');
      navigate('/recipes');
    } catch (error) {
      message.error('Failed to delete recipe');
    }
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'easy': return 'success';
      case 'medium': return 'warning';
      case 'hard': return 'error';
      default: return 'default';
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
      </div>
    );
  }

  if (!recipe) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Title level={3}>Recipe not found</Title>
        <Button type="primary" onClick={() => navigate('/recipes')}>
          Back to Recipes
        </Button>
      </div>
    );
  }

  return (
    <div className="recipe-detail">
      <Row justify="space-between" align="middle" style={{ marginBottom: 24 }}>
        <Col>
          <Button
            icon={<ArrowLeftOutlined />}
            onClick={() => navigate('/recipes')}
            style={{ marginRight: 16 }}
          >
            Back to Recipes
          </Button>
        </Col>
        <Col>
          <Space>
            <Button
              type="primary"
              icon={<EditOutlined />}
              onClick={() => navigate(`/recipes/${recipe.id}/edit`)}
            >
              Edit Recipe
            </Button>
            {hasRole('admin') && (
              <Button
                danger
                icon={<DeleteOutlined />}
                onClick={handleDelete}
              >
                Delete Recipe
              </Button>
            )}
          </Space>
        </Col>
      </Row>

      <Row gutter={[24, 24]}>
        <Col xs={24} lg={16}>
          <Card>
            <Title level={1}>{recipe.title}</Title>
            
            <Space wrap style={{ marginBottom: 16 }}>
              <Tag color="blue">{recipe.cuisine}</Tag>
              <Tag color={getDifficultyColor(recipe.difficulty)}>
                {recipe.difficulty.toUpperCase()}
              </Tag>
              <Tag>{recipe.cooking_time} minutes</Tag>
              {recipe.servings && <Tag>{recipe.servings} servings</Tag>}
            </Space>

            {recipe.tags && recipe.tags.length > 0 && (
              <div style={{ marginBottom: 16 }}>
                <Text strong>Tags: </Text>
                {recipe.tags.map((tag, index) => (
                  <Tag key={index} style={{ margin: '2px' }}>
                    {tag}
                  </Tag>
                ))}
              </div>
            )}

            <Divider />

            <Title level={3}>Ingredients</Title>
            <ul>
              {recipe.ingredients.map((ingredient, index) => (
                <li key={index}>
                  <Text>{ingredient}</Text>
                </li>
              ))}
            </ul>

            <Divider />

            <Title level={3}>Preparation</Title>
            <Paragraph style={{ whiteSpace: 'pre-wrap' }}>
              {recipe.preparation}
            </Paragraph>
          </Card>
        </Col>

        <Col xs={24} lg={8}>
          {recipe.image_url && (
            <Card style={{ marginBottom: 16 }}>
              <Image
                src={recipe.image_url}
                alt={recipe.title}
                style={{ width: '100%' }}
                fallback="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAMIAAADDCAYAAADQvc6UAAABRWlDQ1BJQ0MgUHJvZmlsZQAAKJFjYGASSSwoyGFhYGDIzSspCnJ3UoiIjFJgf8LAwSDCIMogwMCcmFxc4BgQ4ANUwgCjUcG3awyMIPqyLsis7PPOq3QdDFcvjV3jOD1boQVTPQrgSk6TpGpRE9tHWhwg2WXpqhFy8wTRAy1eJUjwIEH3YxADkX4dRCS1A1S9RWA2xJwAHBQoWbS8lAjiC2FoGW5gCgJWagJLWiBEQ75xZWFmEHEIqAl0kBOIKCDgY2NkU7TDiD2FQorIG4wj4ATQJhBcBwL1CxK7SgQYfBzZDAyB2QWQ8/kp4DaUai/k4AT0gsTfz/2cX4VZ5AvGJ9MfiT1jiMGICTDsqKyMCjHnUGQkMuAECjUeQIawYIZpWzJwAOxkYBsYIF2iA2S42IEA6Cy7HWA0Do3gXr0hFkF2A4HhH0f/AM/1kSSIHQ9U4MkC7NgXg1U0hs/8hJm2XZgcYFwP5cMdcWnUYFgGz0iIxMB+4sDASuVGZBYlwh3j+Ioc/t2ZFA2NTuN7e1YgC6s3a34o1+Bsxl4rX1wsAcM9A8DhY0F2q33IWJQIdwDjN5biN1YDAcODn7cWoeQf4H4Jmqrga4fw1c3E2AQ4/rLZOgYG8Tk0hFecGBjUF6T1Tz4WPH4jvDZ4BgHX5K/NgeAfY1k/2w4BwA3oAq8G2xm1hF0+YAAADhlWElmTU0AKgAAAAgAAYdpAAQAAAABAAAAGgAAAAAAAqACAAQAAAABAAAAwqADAAQAAAABAAAAwwAAAAD9b/HnAAAHlklEQVR4Ae3dP3Ik1RnG4W+FgYxN"
              />
            </Card>
          )}

          <Card title="Recipe Info">
            <Row gutter={[8, 8]}>
              <Col span={12}>
                <Text strong>Cuisine:</Text>
              </Col>
              <Col span={12}>
                <Text>{recipe.cuisine}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Difficulty:</Text>
              </Col>
              <Col span={12}>
                <Tag color={getDifficultyColor(recipe.difficulty)}>
                  {recipe.difficulty.toUpperCase()}
                </Tag>
              </Col>
              <Col span={12}>
                <Text strong>Cooking Time:</Text>
              </Col>
              <Col span={12}>
                <Text>{recipe.cooking_time} minutes</Text>
              </Col>
              {recipe.servings && (
                <>
                  <Col span={12}>
                    <Text strong>Servings:</Text>
                  </Col>
                  <Col span={12}>
                    <Text>{recipe.servings}</Text>
                  </Col>
                </>
              )}
              <Col span={12}>
                <Text strong>Created:</Text>
              </Col>
              <Col span={12}>
                <Text>{new Date(recipe.created_at).toLocaleDateString()}</Text>
              </Col>
              <Col span={12}>
                <Text strong>Updated:</Text>
              </Col>
              <Col span={12}>
                <Text>{new Date(recipe.updated_at).toLocaleDateString()}</Text>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default RecipeDetail;

