---
date: 2026-12-01T12:00:00
authors:
  - richard
categories:
  - Machine Learning
tags:
  - C
  - From scratch
  - Neural networks
  - Linear algebra
draft: true
---

# Coding a neural network in C - Part 2

<!-- more -->


## Learning

Learning, or making the neural network give better outputs, means optimizing the
weights.

## Loss function

After doing a forward pass, we end up with an output of our network. If we also have the
ground truth output, Y, we can compare them and see how well the network is doing.

In this case, the output of an XOR network is only one number but, in many other cases, the output is a vector of numbers. It would be really useful to have a single number that serves as a metric of how well the network is matching the ground truth or the label.

This can be achieved using a loss function. The loss function takes in whatever the network came up with and the ground truth label, and it uses some way to compare them and it returns a value where Where zero is a perfect match, and anything above zero is worse. So it doesn't really ma measure how well the network does, but how wrong the network is. So you could see it as the error or the cost or the loss. In the rest of this article, I'll be calling it the loss function.

One of the simplest loss functions we can come up with is called the square loss. And it's calculated by taking the difference of y hat and y and squaring it and if there are multiple y's then just taking the sum of all of them. Oftentimes this is then also multiplied by one half, such that the derivative of this function is a very clean y hat minus y.

$$
L = \frac{1}{2} \sum_i (\hat{y}_i - y_i)^2
\qquad
\frac{\partial L}{\partial \hat{y}_i} = \hat{y}_i - y_i
$$

Let's use this function for now and later look at an improved loss function that we can use.

## Gradient of the loss

So now we're at the stage where we can move an input through our network and compare it with what the output should be. The next step is to make the network learn or to improve the network. And the only way to change the behavior of a network without changing the architecture is by tuning the weights.

The way we're going to tune the weights is we're going to calculate what the weight does to the loss because the loss is a single number so it's easy to to see whether moving a weight up or down moves the loss up or down, and by how much. So this can be considered the gradient or derivative of the loss with respect to one of the weights. And if we calculate this d partial derivative of the loss. For every single weight, we get a sense of how much and in which direction we can adjust every weight to make the network a little bit better. And the definition of a little bit better means a little bit lower loss.

The first method of coming up with the gradient of the loss with respect to each weight is by simply nudging each weight by a little amount, epsilon one by one and each time we nudge a weight we recalculate the entire forward pass and the loss to see what that did to our loss, and that's a way we can approximate the slope of the loss function in the direction of each and every weight.

## Writing it in C

Let's take these theoretical concepts and make them real by coding them up in C.

TODO: Code blocks

## Gradient descent

Now that we've brute forced the gradient of the loss with respect to each weight. we can update the weights in the direction that makes the loss go down. So, the amount we will update each weight is proportional to the inverse of this gradient because that makes it go down. And then we don't want to make too much of an adjustment because this gradient only holds true for the current position of all the weights. If we move too far away from the current position, the gradient will differ and so only locally This inverse of the gradient is the right direction to move into.

## Epochs

Now that we know how to brute force calculate the gradients and do a gradient descent step, let's try to repeat that a bunch of times. And see if over time the network's performance is improving.

TODO: Show how the network is learning and outputting the correct XOR outputs.

## Gradients using back propagation

Our current brute force way of calculating gradients works, but it is very slow and it is inaccurate. So let's talk about a massive improvement to getting the gradients by using math. And using the analytical approach because we can simply start at the loss and see how the previous number, the previous variable in the chain affects the loss. And then we can go one step further back by seeing how the second previous variable affects the The second to last variable and how that one affects the loss. And we can use the chain rule to calculate everything step by step. To make it to because we're still getting the action cards to not be able to.

TOOD: Show the math with drawings and LaTeX

## Implementing back propagation

Let's take what we've calculated and put it to practice in C.
