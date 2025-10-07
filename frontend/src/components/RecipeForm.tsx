import React, { useState, useEffect } from 'react';
import {
  Form,
  Input,
  Button,
  Select,
  InputNumber,
  Card,
  Row,
  Col,
  Typography,
  message,
  Space,
  Tag,
} from 'antd';
import { PlusOutlined, MinusCircleOutlined } from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { Recipe, RecipeCreate, RecipeUpdate } from '../types';
import { recipeService } from '../services/api';

const { Title } = Typography;
const { TextArea } = Input;
const { Option } = Select;

const RecipeForm: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const isEdit = Boolean(id);

  useEffect(() => {
    if (isEdit && id) {
      loadRecipe(id);
    }
  }, [isEdit, id]);

  const loadRecipe = async (recipeId: string) => {
    try {
      setLoading(true);
      const data = await recipeService.getRecipe(recipeId);
      setRecipe(data);
      form.setFieldsValue({
        ...data,
        ingredients: data.ingredients,
        tags: data.tags || [],
      });
    } catch (error) {
      message.error('Failed to load recipe');
      navigate('/recipes');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (values: any) => {
    try {
      setLoading(true);

      // Process ingredients - remove empty strings
      const ingredients = values.ingredients.filter((ingredient: string) => ingredient.trim() !== '');
      
      // Process tags - remove empty strings
      const tags = values.tags?.filter((tag: string) => tag.trim() !== '') || [];

      const recipeData = {
        ...values,
        ingredients,
        tags,
      };

      if (isEdit && id) {
        await recipeService.updateRecipe(id, recipeData as RecipeUpdate);
        message.success('Recipe updated successfully');
      } else {
        await recipeService.createRecipe(recipeData as RecipeCreate);
        message.success('Recipe created successfully');
      }

      navigate('/recipes');
    } catch (error) {
      message.error(isEdit ? 'Failed to update recipe' : 'Failed to create recipe');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    navigate('/recipes');
  };

  return (
    <div className="recipe-form">
      <Row justify="center">
        <Col xs={24} md={16} lg={12}>
          <Card>
            <Title level={2} style={{ textAlign: 'center', marginBottom: 24 }}>
              {isEdit ? 'Edit Recipe' : 'Add New Recipe'}
            </Title>

            <Form
              form={form}
              layout="vertical"
              onFinish={handleSubmit}
              initialValues={{
                difficulty: 'easy',
                servings: 4,
                ingredients: [''],
                tags: [],
              }}
            >
              <Form.Item
                name="title"
                label="Recipe Title"
                rules={[
                  { required: true, message: 'Please enter a recipe title' },
                  { max: 200, message: 'Title must be less than 200 characters' },
                ]}
              >
                <Input placeholder="Enter recipe title" />
              </Form.Item>

              <Row gutter={16}>
                <Col xs={24} sm={12}>
                  <Form.Item
                    name="cuisine"
                    label="Cuisine"
                    rules={[
                      { required: true, message: 'Please enter cuisine type' },
                      { min: 2, message: 'Cuisine must be at least 2 characters' },
                    ]}
                  >
                    <Input placeholder="e.g., Italian, French, Asian" />
                  </Form.Item>
                </Col>
                <Col xs={24} sm={12}>
                  <Form.Item
                    name="difficulty"
                    label="Difficulty"
                    rules={[{ required: true, message: 'Please select difficulty' }]}
                  >
                    <Select>
                      <Option value="easy">Easy</Option>
                      <Option value="medium">Medium</Option>
                      <Option value="hard">Hard</Option>
                    </Select>
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={16}>
                <Col xs={24} sm={12}>
                  <Form.Item
                    name="cooking_time"
                    label="Cooking Time (minutes)"
                    rules={[
                      { required: true, message: 'Please enter cooking time' },
                      { type: 'number', min: 1, message: 'Cooking time must be at least 1 minute' },
                    ]}
                  >
                    <InputNumber min={1} style={{ width: '100%' }} placeholder="30" />
                  </Form.Item>
                </Col>
                <Col xs={24} sm={12}>
                  <Form.Item
                    name="servings"
                    label="Servings"
                    rules={[
                      { type: 'number', min: 1, message: 'Servings must be at least 1' },
                    ]}
                  >
                    <InputNumber min={1} style={{ width: '100%' }} placeholder="4" />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item
                name="ingredients"
                label="Ingredients"
                rules={[
                  { required: true, message: 'Please add at least one ingredient' },
                ]}
              >
                <Form.List name="ingredients">
                  {(fields, { add, remove }) => (
                    <>
                      {fields.map(({ key, name, ...restField }) => (
                        <Space key={key} style={{ display: 'flex', marginBottom: 8 }} align="baseline">
                          <Form.Item
                            {...restField}
                            name={name}
                            rules={[{ required: true, message: 'Missing ingredient' }]}
                            style={{ flex: 1 }}
                          >
                            <Input placeholder="Enter ingredient" />
                          </Form.Item>
                          <MinusCircleOutlined onClick={() => remove(name)} />
                        </Space>
                      ))}
                      <Form.Item>
                        <Button
                          type="dashed"
                          onClick={() => add()}
                          block
                          icon={<PlusOutlined />}
                        >
                          Add Ingredient
                        </Button>
                      </Form.Item>
                    </>
                  )}
                </Form.List>
              </Form.Item>

              <Form.Item
                name="preparation"
                label="Preparation Instructions"
                rules={[
                  { required: true, message: 'Please enter preparation instructions' },
                  { min: 10, message: 'Preparation instructions must be at least 10 characters' },
                ]}
              >
                <TextArea
                  rows={6}
                  placeholder="Enter detailed preparation instructions..."
                />
              </Form.Item>

              <Form.Item
                name="tags"
                label="Tags"
              >
                <Select
                  mode="tags"
                  placeholder="Add tags (optional)"
                  style={{ width: '100%' }}
                  tokenSeparators={[',']}
                />
              </Form.Item>

              <Form.Item
                name="image_url"
                label="Image URL"
              >
                <Input placeholder="https://example.com/image.jpg (optional)" />
              </Form.Item>

              <Form.Item>
                <Space>
                  <Button type="primary" htmlType="submit" loading={loading}>
                    {isEdit ? 'Update Recipe' : 'Create Recipe'}
                  </Button>
                  <Button onClick={handleCancel}>
                    Cancel
                  </Button>
                </Space>
              </Form.Item>
            </Form>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default RecipeForm;


